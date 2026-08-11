export type Layout = "top-bottom" | "left-right";

export type Photo = {file: string; width: number; height: number; layout: Layout};

export const project = {
  location: "Example Location",
  title: "YES, BUT",
  subtitle: "A SURREAL WALK",
  outro: "THE BUILDING STAYED. THE WORLD SHIFTED.",
} as const;

export const photos: Photo[] = [
  {file: "example.jpg", width: 3000, height: 4000, layout: "top-bottom"},
];
