from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from math import ceil, cos, radians, sin
from typing import Iterable

import cadquery as cq
from svgpathtools import parse_path

from app.cadquery.shared.geometry import GeometryError, validate_solid


_NUMBER = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
_TRANSFORM = re.compile(r"([A-Za-z]+)\s*\(([^)]*)\)")
_SKIP_TAGS = {"title", "desc", "metadata", "defs", "style"}
_MAX_CONTOURS = 64
_MAX_POINTS = 3000

Matrix = tuple[float, float, float, float, float, float]
IDENTITY: Matrix = (1, 0, 0, 1, 0, 0)


def _compose(left: Matrix, right: Matrix) -> Matrix:
    a, b, c, d, e, f = left
    g, h, i, j, k, l = right
    return (
        a * g + c * h,
        b * g + d * h,
        a * i + c * j,
        b * i + d * j,
        a * k + c * l + e,
        b * k + d * l + f,
    )


def _parse_transform(value: str | None) -> Matrix:
    result = IDENTITY
    if not value:
        return result
    matches = list(_TRANSFORM.finditer(value))
    if not matches or "".join(match.group(0) for match in matches).replace(" ", "") != value.replace(" ", ""):
        raise GeometryError("Transformação SVG não suportada.")
    for match in matches:
        name = match.group(1)
        values = [float(item) for item in _NUMBER.findall(match.group(2))]
        if name == "matrix" and len(values) == 6:
            transform = tuple(values)
        elif name == "translate" and len(values) in {1, 2}:
            transform = (1, 0, 0, 1, values[0], values[1] if len(values) == 2 else 0)
        elif name == "scale" and len(values) in {1, 2}:
            transform = (values[0], 0, 0, values[-1], 0, 0)
        elif name == "rotate" and len(values) in {1, 3}:
            angle = radians(values[0])
            rotation: Matrix = (cos(angle), sin(angle), -sin(angle), cos(angle), 0, 0)
            if len(values) == 3:
                cx, cy = values[1:]
                transform = _compose(
                    _compose((1, 0, 0, 1, cx, cy), rotation),
                    (1, 0, 0, 1, -cx, -cy),
                )
            else:
                transform = rotation
        else:
            raise GeometryError(f"Transformação SVG {name} inválida ou não suportada.")
        result = _compose(result, transform)
    return result


def _apply_transform(points: Iterable[tuple[float, float]], matrix: Matrix) -> list[tuple[float, float]]:
    a, b, c, d, e, f = matrix
    return [(a * x + c * y + e, b * x + d * y + f) for x, y in points]


def _coordinates(value: str) -> list[float]:
    return [float(item) for item in _NUMBER.findall(value)]


def _closed_path_points(path_data: str) -> list[tuple[float, float]]:
    try:
        path = parse_path(path_data)
    except (TypeError, ValueError) as error:
        raise GeometryError("O atributo d contém um caminho SVG inválido.") from error
    if not path or not path.isclosed():
        raise GeometryError("Todos os caminhos SVG preenchidos devem ser fechados.")
    points: list[tuple[float, float]] = []
    for segment in path:
        sample_count = max(4, min(32, ceil(segment.length(error=0.1) / 3)))
        for index in range(sample_count):
            point = segment.point(index / sample_count)
            points.append((float(point.real), float(point.imag)))
    if len(points) < 3:
        raise GeometryError("Um contorno SVG precisa de pelo menos três pontos.")
    return points


def _element_contours(
    element: ET.Element, matrix: Matrix
) -> list[list[tuple[float, float]]]:
    tag = element.tag.rsplit("}", 1)[-1]
    fill = element.attrib.get("fill", "").strip().lower()
    if fill == "none":
        return []
    if tag == "path":
        data = element.attrib.get("d", "")
        return [_apply_transform(_closed_path_points(data), matrix)]
    if tag in {"polygon", "polyline"}:
        values = _coordinates(element.attrib.get("points", ""))
        if len(values) < 6 or len(values) % 2:
            raise GeometryError("O elemento SVG polygon precisa de três pontos.")
        points = list(zip(values[::2], values[1::2]))
        if tag == "polyline" and points[0] != points[-1]:
            raise GeometryError("Polylines abertas não podem ser extrudadas.")
        return [_apply_transform(points[:-1] if points[0] == points[-1] else points, matrix)]
    if tag == "rect":
        x = float(element.attrib.get("x", "0"))
        y = float(element.attrib.get("y", "0"))
        width = float(element.attrib.get("width", "0"))
        height = float(element.attrib.get("height", "0"))
        if width <= 0 or height <= 0:
            raise GeometryError("Retângulos SVG precisam ter largura e altura positivas.")
        points = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
        return [_apply_transform(points, matrix)]
    if tag in {"circle", "ellipse"}:
        cx = float(element.attrib.get("cx", "0"))
        cy = float(element.attrib.get("cy", "0"))
        rx = float(element.attrib.get("r" if tag == "circle" else "rx", "0"))
        ry = float(element.attrib.get("r" if tag == "circle" else "ry", "0"))
        if rx <= 0 or ry <= 0:
            raise GeometryError("Círculos SVG precisam de raios positivos.")
        points = [
            (cx + rx * cos(2 * 3.141592653589793 * index / 48),
             cy + ry * sin(2 * 3.141592653589793 * index / 48))
            for index in range(48)
        ]
        return [_apply_transform(points, matrix)]
    if tag in _SKIP_TAGS:
        return []
    if tag in {"svg", "g"}:
        contours: list[list[tuple[float, float]]] = []
        local_matrix = _compose(matrix, _parse_transform(element.attrib.get("transform")))
        for child in element:
            contours.extend(_element_contours(child, local_matrix))
        return contours
    raise GeometryError(f"O elemento SVG <{tag}> não é suportado.")


def _contains(point: tuple[float, float], polygon: list[tuple[float, float]]) -> bool:
    x, y = point
    inside = False
    previous = polygon[-1]
    for current in polygon:
        x1, y1 = current
        x2, y2 = previous
        if (y1 > y) != (y2 > y):
            crossing_x = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < crossing_x:
                inside = not inside
        previous = current
    return inside


def _nesting_depth(index: int, contours: list[list[tuple[float, float]]]) -> int:
    point = contours[index][0]
    return sum(
        1
        for other_index, contour in enumerate(contours)
        if other_index != index and _contains(point, contour)
    )


def extrude_svg(markup: str, width_mm: float, thickness_mm: float) -> cq.Workplane:
    if len(markup) > 12_000:
        raise GeometryError("O SVG excede o limite de 12.000 caracteres.")
    try:
        root = ET.fromstring(markup)
    except ET.ParseError as error:
        raise GeometryError("O documento SVG não é XML válido.") from error
    if root.tag.rsplit("}", 1)[-1] != "svg":
        raise GeometryError("O documento enviado não tem raiz SVG.")

    contours = _element_contours(root, IDENTITY)
    contours = [
        contour
        for contour in contours
        if len(contour) >= 3
        and abs(
            sum(
                contour[index][0] * contour[(index + 1) % len(contour)][1]
                - contour[(index + 1) % len(contour)][0] * contour[index][1]
                for index in range(len(contour))
            )
        ) > 1e-8
    ]
    point_count = sum(len(contour) for contour in contours)
    if not contours or len(contours) > _MAX_CONTOURS or point_count > _MAX_POINTS:
        raise GeometryError("O SVG precisa conter contornos fechados dentro do limite de complexidade.")

    all_points = [point for contour in contours for point in contour]
    minimum_x = min(point[0] for point in all_points)
    minimum_y = min(point[1] for point in all_points)
    maximum_x = max(point[0] for point in all_points)
    maximum_y = max(point[1] for point in all_points)
    source_width = maximum_x - minimum_x
    if source_width <= 0 or width_mm <= 0 or thickness_mm <= 0:
        raise GeometryError("A largura e a espessura devem ser positivas.")
    scale = width_mm / source_width
    normalized = [
        [((x - minimum_x) * scale, (maximum_y - y) * scale) for x, y in contour]
        for contour in contours
    ]
    depths = [_nesting_depth(index, normalized) for index in range(len(normalized))]
    result: cq.Workplane | None = None
    for index, contour in enumerate(normalized):
        if depths[index] % 2:
            continue
        solid = cq.Workplane("XY").polyline(contour).close().extrude(thickness_mm)
        for hole_index, hole in enumerate(normalized):
            if depths[hole_index] == depths[index] + 1 and _contains(hole[0], contour):
                cutter = cq.Workplane("XY").polyline(hole).close().extrude(thickness_mm + 1)
                solid = solid.cut(cutter)
        result = solid if result is None else result.union(solid)

    if result is None:
        raise GeometryError("O SVG não contém uma forma extrudável.")
    validate_solid(result)
    return result
