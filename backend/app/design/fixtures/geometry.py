from math import radians

import cadquery as cq


class FixtureValidationError(ValueError):
    pass


def apply_lamp_fixture(shell: cq.Workplane, parameters: dict) -> cq.Workplane:
    fixture_type = str(parameters.get("fixtureType", "e27_direct"))
    height = float(parameters.get("fixtureMountHeight", 18))
    thickness = float(parameters.get("fixtureWallThickness", 2))

    if fixture_type in {"e27_direct", "e14_direct"}:
        diameter = float(parameters.get("fixtureSocketDiameter", 41 if fixture_type == "e27_direct" else 28))
        clearance = float(parameters.get("fixtureClearance", 0.8))
        if diameter <= 0 or height <= 0 or thickness <= 0:
            raise FixtureValidationError("Parâmetros do soquete direto inválidos.")

        outer_diameter = diameter + clearance * 2 + thickness * 2
        outer = cq.Workplane("XY").circle(outer_diameter / 2).extrude(height)
        inner = cq.Workplane("XY").circle(max(2, diameter - clearance)).extrude(height + 2).translate((0, 0, -1))
        ring = outer.cut(inner)

        cable_radius = max(2.5, thickness)
        cable = cq.Workplane("XZ").circle(cable_radius).extrude(outer_diameter + 4)
        ring = ring.union(cable.translate((0, -outer_diameter / 2, height * 0.45)))

        braces = cq.Workplane("XY")
        for angle in (0, 90, 180, 270):
            brace = cq.Workplane("XY").box(outer_diameter, thickness, height * 0.55, centered=(True, True, False)).rotate((0, 0, 0), (0, 0, 1), angle).translate((0, 0, height * 0.2))
            braces = braces.union(brace)
        return shell.union(ring).union(braces).clean()

    if fixture_type in {"traditional_cross", "reinforced_cross"}:
        arm_count = int(parameters.get("crossArmCount", 4))
        arm_width = float(parameters.get("crossArmWidth", 12))
        arm_thickness = float(parameters.get("crossArmThickness", 2.5))
        center_diameter = float(parameters.get("crossCenterDiameter", 35))
        if arm_count < 3 or arm_count > 8 or arm_width <= 0 or arm_thickness <= 0 or center_diameter <= 0:
            raise FixtureValidationError("Parâmetros da cruzeta inválidos.")

        central = cq.Workplane("XY").circle(center_diameter / 2).extrude(height)
        cross = central
        for index in range(arm_count):
            arm = (
                cq.Workplane("XY")
                .box(arm_width, center_diameter * 1.55, arm_thickness, centered=(True, True, False))
                .rotate((0, 0, 0), (0, 0, 1), index * 360 / arm_count)
                .translate((0, 0, height - arm_thickness))
            )
            cross = cross.union(arm)

        reinforcement = cq.Workplane("XY")
        if fixture_type == "reinforced_cross":
            reinforcement = cq.Workplane("XY").circle(center_diameter * 0.72).extrude(max(arm_thickness * 2, height * 0.35)).translate((0, 0, height * 0.08))
            cross = cross.union(reinforcement)
        return shell.union(cross).clean()

    if fixture_type == "custom":
        custom_height = max(height, thickness)
        custom = cq.Workplane("XY").circle(max(8, float(parameters.get("fixtureSocketDiameter", 30)) / 2)).extrude(custom_height)
        return shell.union(custom).clean()

    raise FixtureValidationError("Tipo de fixação não suportado.")
