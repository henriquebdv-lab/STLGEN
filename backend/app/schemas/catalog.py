from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Literal


ParameterKind = Literal["number", "integer", "text", "choice"]


@dataclass(frozen=True)
class ParameterSpec:
    id: str
    label: str
    kind: ParameterKind
    default: float | int | str
    minimum: float | None = None
    maximum: float | None = None
    step: float | None = None
    unit: str | None = None
    options: tuple[str, ...] = ()
    max_length: int | None = None

    def public_data(self) -> dict[str, Any]:
        data: dict[str, Any] = {
            "id": self.id,
            "label": self.label,
            "kind": self.kind,
            "default": self.default,
        }
        if self.minimum is not None:
            data["minimum"] = self.minimum
        if self.maximum is not None:
            data["maximum"] = self.maximum
        if self.step is not None:
            data["step"] = self.step
        if self.unit:
            data["unit"] = self.unit
        if self.options:
            data["options"] = list(self.options)
        if self.max_length is not None:
            data["max_length"] = self.max_length
        return data


@dataclass(frozen=True)
class ModelSpec:
    id: str
    category: str
    category_label: str
    name: str
    description: str
    parameters: tuple[ParameterSpec, ...]

    def public_data(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "category": self.category,
            "category_label": self.category_label,
            "name": self.name,
            "description": self.description,
            "parameters": [parameter.public_data() for parameter in self.parameters],
        }


class CatalogValidationError(ValueError):
    def __init__(self, message: str, fields: dict[str, str] | None = None) -> None:
        super().__init__(message)
        self.fields = fields or {}


def number(
    identifier: str,
    label: str,
    default: float,
    minimum: float,
    maximum: float,
    step: float = 1,
    unit: str = "mm",
) -> ParameterSpec:
    return ParameterSpec(
        identifier, label, "number", default, minimum, maximum, step, unit
    )


def integer(
    identifier: str,
    label: str,
    default: int,
    minimum: int,
    maximum: int,
) -> ParameterSpec:
    return ParameterSpec(identifier, label, "integer", default, minimum, maximum, 1)


def text(
    identifier: str,
    label: str,
    default: str,
    max_length: int,
) -> ParameterSpec:
    return ParameterSpec(
        identifier, label, "text", default, max_length=max_length
    )


def choice(
    identifier: str,
    label: str,
    default: str,
    options: tuple[str, ...],
) -> ParameterSpec:
    return ParameterSpec(
        identifier, label, "choice", default, options=options
    )


def validate_parameters(
    spec: ModelSpec, payload: Any
) -> dict[str, float | int | str]:
    if not isinstance(payload, dict):
        raise CatalogValidationError("parameters deve ser um objeto JSON.")

    fields = {parameter.id: parameter for parameter in spec.parameters}
    unknown = set(payload) - set(fields)
    if unknown:
        names = ", ".join(sorted(str(name) for name in unknown))
        raise CatalogValidationError(
            f"Parâmetros desconhecidos para {spec.name}: {names}.",
            {name: "Parâmetro não suportado." for name in unknown if isinstance(name, str)},
        )

    validated: dict[str, float | int | str] = {}
    errors: dict[str, str] = {}
    for identifier, definition in fields.items():
        value = payload.get(identifier, definition.default)
        if definition.kind in {"number", "integer"}:
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors[identifier] = "Informe um número válido."
                continue
            numeric_value = float(value)
            if not math.isfinite(numeric_value):
                errors[identifier] = "O valor deve ser finito."
                continue
            if (
                definition.minimum is not None
                and numeric_value < definition.minimum
            ) or (
                definition.maximum is not None
                and numeric_value > definition.maximum
            ):
                errors[identifier] = (
                    f"O valor deve estar entre {definition.minimum:g} e "
                    f"{definition.maximum:g}."
                )
                continue
            if definition.kind == "integer":
                if not numeric_value.is_integer():
                    errors[identifier] = "Informe um número inteiro."
                    continue
                validated[identifier] = int(numeric_value)
            else:
                validated[identifier] = numeric_value
        elif definition.kind == "text":
            if not isinstance(value, str):
                errors[identifier] = "Informe um texto válido."
                continue
            cleaned = value.strip()
            if not cleaned or (
                definition.max_length is not None
                and len(cleaned) > definition.max_length
            ):
                errors[identifier] = (
                    f"O texto deve ter entre 1 e {definition.max_length} caracteres."
                )
                continue
            validated[identifier] = cleaned
        elif definition.kind == "choice":
            if not isinstance(value, str) or value not in definition.options:
                errors[identifier] = "Selecione uma opção válida."
                continue
            validated[identifier] = value
        else:
            errors[identifier] = "Tipo de parâmetro não suportado."

    if errors:
        raise CatalogValidationError("Há parâmetros inválidos.", errors)
    return validated
