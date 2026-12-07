export interface PreviewParameters {
  height: number;
  diameter: number;
  wallThickness: number;
}

export type PreviewSocketStatus = "connecting" | "connected" | "disconnected";

export const DEFAULT_PREVIEW_PARAMETERS: PreviewParameters = {
  height: 110,
  diameter: 72,
  wallThickness: 2,
};
