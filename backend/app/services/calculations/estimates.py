from math import isfinite


MATERIALS = {
    "PLA": {"density_g_cm3": 1.24, "label": "PLA"},
    "PETG": {"density_g_cm3": 1.27, "label": "PETG"},
}

FILAMENT_DIAMETER_MM = 1.75


class CalculationValidationError(ValueError):
    def __init__(self, message: str, fields: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.fields = fields or {}


def calculate_estimate(
    volume_mm3: float,
    material: str,
    infill_percent: float,
) -> dict[str, float | str]:
    if not isfinite(volume_mm3) or volume_mm3 <= 0:
        raise CalculationValidationError("O volume da malha deve ser positivo.")

    normalized_material = material.upper().strip()
    if normalized_material not in MATERIALS:
        raise CalculationValidationError(
            "O material deve ser PLA ou PETG.",
            {"material": "Selecione PLA ou PETG."},
        )

    if not isfinite(infill_percent) or not 0 <= infill_percent <= 100:
        raise CalculationValidationError(
            "O preenchimento deve estar entre 0% e 100%.",
            {"infill_percent": "Use um valor entre 0 e 100."},
        )

    infill_factor = infill_percent / 100
    effective_volume_mm3 = volume_mm3 * infill_factor
    density_g_cm3 = MATERIALS[normalized_material]["density_g_cm3"]
    weight_g = effective_volume_mm3 / 1000 * density_g_cm3

    filament_area_mm2 = 3.141592653589793 * (FILAMENT_DIAMETER_MM / 2) ** 2
    filament_length_m = effective_volume_mm3 / filament_area_mm2 / 1000

    return {
        "material": normalized_material,
        "density_g_cm3": density_g_cm3,
        "infill_percent": infill_percent,
        "source_volume_mm3": volume_mm3,
        "effective_volume_mm3": effective_volume_mm3,
        "weight_g": weight_g,
        "filament_length_m": filament_length_m,
        "filament_diameter_mm": float(FILAMENT_DIAMETER_MM),
        "estimate_method": "geometric-hypothesis",
    }
