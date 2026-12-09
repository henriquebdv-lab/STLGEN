from __future__ import annotations

import struct
from typing import Protocol

import cadquery as cq


class ExportFormatError(ValueError):
    pass


class ModelExporter(Protocol):
    extension: str
    mime_type: str

    def export(self, workplane: cq.Workplane, resolution: object | None = None) -> bytes: ...


class STLExporter:
    extension = "stl"
    mime_type = "model/stl"

    def export(self, workplane: cq.Workplane, resolution: object | None = None) -> bytes:
        linear_tolerance = getattr(resolution, "linear_tolerance", 0.25)
        angular_tolerance = getattr(resolution, "angular_tolerance", 0.12)
        triangles = workplane.val().tessellate(linear_tolerance, angular_tolerance)
        vertices, faces = triangles
        if not vertices or not faces:
            raise ExportFormatError("A malha STL não contém geometria válida.")

        output = bytearray(b"\0" * 80)
        output += struct.pack("<I", len(faces))
        for face in faces:
            point_a = vertices[face[0]]
            point_b = vertices[face[1]]
            point_c = vertices[face[2]]
            ax, ay, az = point_a.x, point_a.y, point_a.z
            bx, by, bz = point_b.x, point_b.y, point_b.z
            cx, cy, cz = point_c.x, point_c.y, point_c.z
            abx, aby, abz = bx - ax, by - ay, bz - az
            acx, acy, acz = cx - ax, cy - ay, cz - az
            nx = aby * acz - abz * acy
            ny = abz * acx - abx * acz
            nz = abx * acy - aby * acx
            length = (nx * nx + ny * ny + nz * nz) ** 0.5 or 1.0
            normal = (nx / length, ny / length, nz / length)
            output += struct.pack("<3f", *normal)
            output += struct.pack("<9f", ax, ay, az, bx, by, bz, cx, cy, cz)
            output += struct.pack("<H", 0)
        return bytes(output)


class OBJExporter:
    extension = "obj"
    mime_type = "text/plain"

    def export(self, workplane: cq.Workplane, resolution: object | None = None) -> bytes:
        linear_tolerance = getattr(resolution, "linear_tolerance", 0.25)
        angular_tolerance = getattr(resolution, "angular_tolerance", 0.12)
        vertices, faces = workplane.val().tessellate(linear_tolerance, angular_tolerance)
        if not vertices or not faces:
            raise ExportFormatError("A malha OBJ não contém geometria válida.")

        lines = ["# HBDV 3D Studio export", "o hbdv_model"]
        lines.extend(f"v {v.x:.6f} {v.y:.6f} {v.z:.6f}" for v in vertices)
        lines.extend(
            f"f {face[0] + 1} {face[1] + 1} {face[2] + 1}" for face in faces
        )
        return ("\n".join(lines) + "\n").encode("utf-8")


class ThreeMFExporter:
    extension = "3mf"
    mime_type = "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"

    def export(self, workplane: cq.Workplane, resolution: object | None = None) -> bytes:
        linear_tolerance = getattr(resolution, "linear_tolerance", 0.25)
        angular_tolerance = getattr(resolution, "angular_tolerance", 0.12)
        vertices, faces = workplane.val().tessellate(linear_tolerance, angular_tolerance)
        if not vertices or not faces:
            raise ExportFormatError("A malha 3MF não contém geometria válida.")

        from io import BytesIO
        from zipfile import ZIP_DEFLATED, ZipFile

        vertex_xml = "".join(
            f'<vertex x="{v.x:.6f}" y="{v.y:.6f}" z="{v.z:.6f}"/>'
            for v in vertices
        )
        triangle_xml = "".join(
            f'<triangle v1="{face[0]}" v2="{face[1]}" v3="{face[2]}"/>'
            for face in faces
        )
        model = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<model unit="millimeter" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">'
            '<resources><object id="1" type="model"><mesh>'
            f'<vertices>{vertex_xml}</vertices><triangles>{triangle_xml}</triangles>'
            '</mesh></object></resources><build><item objectid="1"/></build></model>'
        )
        content_types = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
            '</Types>'
        )
        relationships = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
            '</Relationships>'
        )

        buffer = BytesIO()
        with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", content_types)
            archive.writestr("_rels/.rels", relationships)
            archive.writestr("3D/3dmodel.model", model)
        return buffer.getvalue()
