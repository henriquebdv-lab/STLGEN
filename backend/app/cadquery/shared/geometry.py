from __future__ import annotations

from math import cos, radians, sin
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import cadquery as cq


class GeometryError(ValueError):
    pass


def _polygon_points(sides: int, radius: float, phase: float = 0) -> list[tuple[float, float]]:
    return [
        (
            radius * cos(radians(phase + index * 360 / sides)),
            radius * sin(radians(phase + index * 360 / sides)),
        )
        for index in range(sides)
    ]


def _section(
    radius: float, sides: int, phase: float = 0
) -> cq.Workplane:
    if sides == 0:
        return cq.Workplane("XY").circle(radius)
    return cq.Workplane("XY").polyline(_polygon_points(sides, radius, phase)).close()


def _lofted_solid(
    radius_sections: list[tuple[float, float]],
    sides: int,
    phase: float,
    twist_degrees: float = 0,
) -> cq.Workplane:
    profile = cq.Workplane("XY")
    previous_z: float | None = None
    for z, radius in radius_sections:
        if previous_z is not None and z <= previous_z:
            raise GeometryError("As seções geométricas devem subir em Z.")
        section_phase = phase + twist_degrees * (z / radius_sections[-1][0])
        if previous_z is not None:
            profile = profile.workplane(offset=z - previous_z)
        if sides == 0:
            profile = profile.circle(radius)
        else:
            profile = profile.polyline(
                _polygon_points(sides, radius, section_phase)
            ).close()
        previous_z = z
    return profile.loft(combine=True)


def make_hollow_vessel(
    *,
    height: float,
    bottom_diameter: float,
    top_diameter: float,
    wall_thickness: float,
    sides: int = 0,
    bottom_thickness: float | None = None,
    twist_degrees: float = 0,
    rounding: float = 0,
) -> cq.Workplane:
    if height <= 0 or bottom_diameter <= 0 or top_diameter <= 0:
        raise GeometryError("As dimensões do vaso devem ser positivas.")
    if sides != 0 and sides < 3:
        raise GeometryError("Um polígono precisa de pelo menos três faces.")
    if wall_thickness <= 0 or wall_thickness * 2 >= min(bottom_diameter, top_diameter):
        raise GeometryError("A espessura da parede não cabe no diâmetro.")

    base = bottom_thickness if bottom_thickness is not None else wall_thickness
    if base <= 0 or base >= height:
        raise GeometryError("A espessura da base deve ser menor que a altura.")

    bottom_radius = bottom_diameter / 2
    top_radius = top_diameter / 2
    inner_bottom = bottom_radius - wall_thickness
    inner_top = top_radius - wall_thickness

    if twist_degrees and sides == 0:
        sides = 12
    if twist_degrees:
        section_count = max(8, min(32, int(abs(twist_degrees) / 18) + 1))
        outer_sections = [
            (
                height * index / section_count,
                bottom_radius + (top_radius - bottom_radius) * index / section_count,
            )
            for index in range(section_count + 1)
        ]
        inner_sections = [
            (
                base + (height + 1 - base) * index / section_count,
                inner_bottom + (inner_top - inner_bottom) * index / section_count,
            )
            for index in range(section_count + 1)
        ]
        outer = _lofted_solid(outer_sections, sides, 0, twist_degrees)
        inner = _lofted_solid(inner_sections, sides, 0, twist_degrees)
    else:
        outer = _lofted_solid(
            [(0, bottom_radius), (height, top_radius)], sides, 0
        )
        inner = _lofted_solid(
            [(base, inner_bottom), (height + 1, inner_top)], sides, 0
        )

    vessel = outer.cut(inner)
    if rounding > 0:
        fillet_radius = min(rounding, wall_thickness * 0.4, height * 0.1)
        if fillet_radius > 0:
            vessel = vessel.edges(">Z").fillet(fillet_radius)
    validate_solid(vessel)
    return vessel


def make_low_poly_vessel(
    *,
    height: float,
    bottom_diameter: float,
    top_diameter: float,
    wall_thickness: float,
    sides: int,
    rounding: float = 0,
) -> cq.Workplane:
    if height <= 0 or sides < 4:
        raise GeometryError("Dimensões inválidas para o vaso low poly.")
    bottom_radius = bottom_diameter / 2
    top_radius = top_diameter / 2
    outer_sections = [
        (0, bottom_radius),
        (height * 0.22, bottom_radius * 0.9),
        (height * 0.48, (bottom_radius + top_radius) * 0.52),
        (height * 0.76, top_radius * 0.92),
        (height, top_radius),
    ]
    return make_profiled_vessel(
        outer_sections=outer_sections,
        height=height,
        wall_thickness=wall_thickness,
        sides=sides,
        rounding=rounding,
    )


def make_profiled_vessel(
    *,
    outer_sections: list[tuple[float, float]],
    height: float,
    wall_thickness: float,
    sides: int,
    base_thickness: float | None = None,
    rounding: float = 0,
) -> cq.Workplane:
    if height <= 0 or sides < 3 or wall_thickness <= 0:
        raise GeometryError("Parâmetros inválidos para um vaso facetado.")
    if len(outer_sections) < 2 or outer_sections[0][0] != 0:
        raise GeometryError("O perfil do vaso deve começar na base.")
    if outer_sections[-1][0] != height:
        raise GeometryError("O perfil do vaso deve terminar na altura total.")
    for index, (z, radius) in enumerate(outer_sections):
        if radius <= wall_thickness or (index and z <= outer_sections[index - 1][0]):
            raise GeometryError("O perfil do vaso possui seções inválidas.")

    base = base_thickness if base_thickness is not None else wall_thickness
    if base <= 0 or base >= height:
        raise GeometryError("A base deve ser mais fina que a altura do vaso.")

    lower = outer_sections[0]
    upper = outer_sections[1]
    for section in outer_sections[1:]:
        if section[0] >= base:
            upper = section
            break
        lower = section
    interpolation = (base - lower[0]) / (upper[0] - lower[0])
    start_radius = lower[1] + (upper[1] - lower[1]) * interpolation
    inner_sections = [(base, start_radius - wall_thickness)]
    inner_sections.extend(
        (z, radius - wall_thickness)
        for z, radius in outer_sections
        if z > base
    )
    top_radius = outer_sections[-1][1] - wall_thickness
    inner_sections.append((height + 1, top_radius))

    fillet_radius = min(rounding, wall_thickness * 0.4, height * 0.1)
    if fillet_radius > 0:
        outer = _lofted_solid(outer_sections, sides, 0).edges(">Z").fillet(
            fillet_radius
        )
    else:
        outer = _lofted_solid(outer_sections, sides, 0)
    inner = _lofted_solid(inner_sections, sides, 0)
    vessel = outer.cut(inner)
    validate_solid(vessel)
    return vessel


def make_rounded_tray(
    *,
    width: float,
    depth: float,
    height: float,
    wall_thickness: float,
    corner_radius: float,
    bottom_thickness: float | None = None,
) -> cq.Workplane:
    base = bottom_thickness if bottom_thickness is not None else wall_thickness
    if min(width, depth, height, wall_thickness, base) <= 0:
        raise GeometryError("As dimensões da bandeja devem ser positivas.")
    if width <= 2 * wall_thickness or depth <= 2 * wall_thickness or base >= height:
        raise GeometryError("A parede ou base não cabe nas dimensões da bandeja.")
    radius = min(corner_radius, width / 2 - wall_thickness, depth / 2 - wall_thickness)
    outer = cq.Workplane("XY").box(width, depth, height, centered=(True, True, False))
    inner = (
        cq.Workplane("XY")
        .box(
            width - 2 * wall_thickness,
            depth - 2 * wall_thickness,
            height + 1,
            centered=(True, True, False),
        )
        .translate((0, 0, base))
    )
    if radius > 0:
        outer = outer.edges("|Z").fillet(radius)
        inner = inner.edges("|Z").fillet(max(0.1, radius - wall_thickness))
    tray = outer.cut(inner)
    validate_solid(tray)
    return tray


def add_rectangular_dividers(
    base: cq.Workplane,
    *,
    width: float,
    depth: float,
    height: float,
    wall: float,
    columns: int,
    rows: int,
) -> cq.Workplane:
    result = base
    for column in range(1, columns):
        x = -width / 2 + width * column / columns
        divider = (
            cq.Workplane("XY")
            .box(wall, depth - 2 * wall, height, centered=(True, True, False))
            .translate((x, 0, wall))
        )
        result = result.union(divider)
    for row in range(1, rows):
        y = -depth / 2 + depth * row / rows
        divider = (
            cq.Workplane("XY")
            .box(width - 2 * wall, wall, height, centered=(True, True, False))
            .translate((0, y, wall))
        )
        result = result.union(divider)
    validate_solid(result)
    return result


def make_threaded_solid(
    *,
    core_radius: float,
    pitch: float,
    length: float,
    depth: float,
) -> cq.Workplane:
    if min(core_radius, pitch, length, depth) <= 0 or depth >= core_radius * 0.25:
        raise GeometryError("Parâmetros de rosca fora dos limites geométricos.")
    helix = cq.Wire.makeHelix(pitch, length, core_radius)
    half_width = min(pitch * 0.24, depth * 0.9)
    profile = (
        cq.Workplane("XZ")
        .polyline(
            [
                (core_radius - depth / 2, -half_width),
                (core_radius + depth / 2, 0),
                (core_radius - depth / 2, half_width),
            ]
        )
        .close()
    )
    return profile.sweep(helix, isFrenet=True)


def make_threaded_jar(
    *,
    height: float,
    diameter: float,
    wall_thickness: float,
    pitch: float,
    thread_depth: float,
    clearance: float,
    lid_style: str,
) -> cq.Workplane:
    radius = diameter / 2
    if radius <= wall_thickness * 2 or height <= wall_thickness * 2:
        raise GeometryError("Dimensões insuficientes para o pote.")

    thread_length = min(height * 0.32, pitch * 5)
    thread_length = max(pitch * 1.5, thread_length)
    body = make_hollow_vessel(
        height=height,
        bottom_diameter=diameter,
        top_diameter=diameter,
        wall_thickness=wall_thickness,
        bottom_thickness=wall_thickness * 1.5,
    )
    if lid_style == "threaded":
        male_thread = make_threaded_solid(
            core_radius=radius + thread_depth * 0.25,
            pitch=pitch,
            length=thread_length,
            depth=thread_depth,
        ).translate((0, 0, height - thread_length + pitch * 0.12))
        body = body.union(male_thread)
    elif lid_style == "snap":
        locking_lip = (
            cq.Workplane("XY")
            .circle(radius + wall_thickness * 0.65)
            .circle(radius - wall_thickness * 0.2)
            .extrude(wall_thickness * 0.7)
            .translate((0, 0, height - wall_thickness * 1.1))
        )
        body = body.union(locking_lip)

    if lid_style == "threaded":
        lid_height = max(wall_thickness * 2, thread_length + wall_thickness * 1.2)
    else:
        lid_height = max(wall_thickness * 2, pitch * 1.7)
    cap_thickness = min(wall_thickness, lid_height * 0.4)
    lid_outer_radius = radius + wall_thickness * 2 + thread_depth + clearance
    lid_inner_radius = radius + (
        thread_depth if lid_style == "threaded" else 0
    ) + clearance
    if lid_inner_radius <= 0 or lid_outer_radius <= lid_inner_radius:
        raise GeometryError("A folga da tampa não é compatível com a parede.")
    lid = cq.Workplane("XY").circle(lid_outer_radius).extrude(lid_height)
    recess = (
        cq.Workplane("XY")
        .circle(lid_inner_radius)
        .extrude(lid_height - cap_thickness)
    )
    lid = lid.cut(recess)
    if lid_style == "threaded":
        female_thread = make_threaded_solid(
            core_radius=lid_inner_radius + thread_depth / 2,
            pitch=pitch,
            length=thread_length,
            depth=thread_depth,
        ).translate((0, 0, lid_height - thread_length))
        lid = lid.cut(female_thread)
    elif lid_style == "snap":
        locking_lip = (
            cq.Workplane("XY")
            .circle(lid_inner_radius + wall_thickness * 0.55)
            .circle(lid_inner_radius - wall_thickness * 0.15)
            .extrude(wall_thickness * 0.8)
        )
        lid = lid.union(locking_lip)

    lid = lid.translate((0, 0, height - lid_height))
    compound = cq.Compound.makeCompound([body.val(), lid.val()])
    result = cq.Workplane("XY").newObject([compound])
    validate_solid(result)
    return result


def make_phone_stand(
    *,
    width: float,
    depth: float,
    height: float,
    thickness: float,
    angle: float,
    slot_width: float,
) -> cq.Workplane:
    if not 15 <= angle <= 80:
        raise GeometryError("O ângulo do suporte deve estar entre 15 e 80 graus.")
    if slot_width >= width - thickness * 2:
        raise GeometryError("A abertura do suporte excede a largura disponível.")
    base = cq.Workplane("XY").box(
        width, depth, thickness, centered=(True, True, False)
    )
    cable_opening = (
        cq.Workplane("XY")
        .slot2D(slot_width, min(thickness * 2.5, depth * 0.2))
        .extrude(thickness + 1)
        .translate((0, 0, -0.5))
    )
    base = base.cut(cable_opening)
    back_bottom = depth * 0.18
    back_top = max(thickness, back_bottom - height / max(1.0, sin(radians(angle))))
    back = (
        cq.Workplane("YZ")
        .polyline(
            [
                (back_bottom, thickness),
                (back_bottom + thickness, thickness),
                (back_top + thickness, height + thickness),
                (back_top, height + thickness),
            ]
        )
        .close()
        .extrude(width / 2, both=True)
    )
    stop = (
        cq.Workplane("XY")
        .box(width, thickness, height * 0.12, centered=(True, True, False))
        .translate((0, -depth / 2 + thickness, thickness))
    )
    support = base.union(back).union(stop)
    validate_solid(support)
    return support


def validate_solid(workplane: cq.Workplane) -> None:
    shape = workplane.val()
    if shape.isNull() or not shape.isValid():
        raise GeometryError("O gerador produziu uma geometria CAD inválida.")
    if shape.Volume() <= 0:
        raise GeometryError("O gerador produziu um sólido sem volume.")


def mesh_payload(
    workplane: cq.Workplane,
    *,
    linear_tolerance: float = 0.5,
    angular_tolerance: float = 0.2,
    resolution_segments: int | None = None,
) -> dict[str, Any]:
    validate_solid(workplane)
    vertices, triangles = workplane.val().tessellate(
        linear_tolerance, angular_tolerance
    )
    if not vertices or not triangles:
        raise GeometryError("Não foi possível triangular a geometria gerada.")
    bounds = workplane.val().BoundingBox()
    return {
        "vertices": [[vertex.x, vertex.y, vertex.z] for vertex in vertices],
        "triangles": [list(triangle) for triangle in triangles],
        "volume_mm3": workplane.val().Volume(),
        "width_mm": bounds.xlen,
        "depth_mm": bounds.ylen,
        "height_mm": bounds.zlen,
        "resolution_segments": resolution_segments,
    }


def export_stl_bytes(workplane: cq.Workplane) -> bytes:
    validate_solid(workplane)
    with TemporaryDirectory(prefix="hbdv-stl-") as directory:
        output_path = Path(directory) / "model.stl"
        cq.exporters.export(
            workplane,
            str(output_path),
            exportType="STL",
            tolerance=0.15,
            angularTolerance=0.12,
        )
        return output_path.read_bytes()
