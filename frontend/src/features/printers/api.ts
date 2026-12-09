import { apiRequest } from "../../api/client";

export interface PrinterProfile {
  id: number;
  name: string;
  width_mm: number;
  depth_mm: number;
  height_mm: number;
  is_default: boolean;
}

export interface PrinterInput {
  name: string;
  width_mm: number;
  depth_mm: number;
  height_mm: number;
}

export const printersApi = {
  list: () => apiRequest<{ printers: PrinterProfile[]; default_printer_id: number }>("/printers"),
  create: (printer: PrinterInput) =>
    apiRequest<{ printer: PrinterProfile }>("/printers", { method: "POST", body: JSON.stringify(printer) }),
  update: (id: number, printer: PrinterInput) =>
    apiRequest<{ printer: PrinterProfile }>(`/printers/${id}`, { method: "PUT", body: JSON.stringify(printer) }),
  remove: (id: number) =>
    apiRequest<{ message: string }>(`/printers/${id}`, { method: "DELETE", body: "{}" }),
  setDefault: (id: number) =>
    apiRequest<{ printer: PrinterProfile }>(`/printers/${id}/default`, { method: "POST", body: "{}" }),
  duplicate: (id: number) =>
    apiRequest<{ printer: PrinterProfile }>(`/printers/${id}/duplicate`, { method: "POST", body: "{}" }),
};
