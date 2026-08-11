import type {CSSProperties} from "react";
import {
  AbsoluteFill,
  Easing,
  Img,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import {photos, project, type Layout, type Photo} from "./generated-manifest";

export const WIDTH = 2160;
export const HEIGHT = 3840;
export const FPS = 30;
const INTRO_FRAMES = 66;
const PAIR_FRAMES = 42;
const OUTRO_FRAMES = 54;
export const TOTAL_FRAMES = INTRO_FRAMES + photos.length * PAIR_FRAMES + OUTRO_FRAMES;

const colors = {
  ivory: "#F3F0E8",
  ink: "#101010",
  blue: "#082A38",
  cyan: "#23A7A9",
};

const editorial: CSSProperties = {
  fontFamily: "Arial, Helvetica, sans-serif",
  letterSpacing: "0.02em",
};

type Crop = {x: number; y: number; w: number; h: number};

const getCrops = (layout: Layout): {yes: Crop; but: Crop} =>
  layout === "top-bottom"
    ? {
        yes: {x: 0.025, y: 0.019, w: 0.95, h: 0.477},
        but: {x: 0.025, y: 0.522, w: 0.95, h: 0.461},
      }
    : {
        yes: {x: 0.018, y: 0.029, w: 0.472, h: 0.947},
        but: {x: 0.511, y: 0.029, w: 0.471, h: 0.947},
      };

const getCardSize = (photo: Photo, crop: Crop) => {
  const aspect = (photo.width * crop.w) / (photo.height * crop.h);
  const maxWidth = 1900;
  const maxHeight = 2860;
  return aspect > maxWidth / maxHeight
    ? {width: maxWidth, height: maxWidth / aspect}
    : {width: maxHeight * aspect, height: maxHeight};
};

const CroppedPanel: React.FC<{photo: Photo; crop: Crop; style?: CSSProperties}> = ({
  photo,
  crop,
  style,
}) => {
  const card = getCardSize(photo, crop);
  const imageWidth = card.width / crop.w;
  const imageHeight = card.height / crop.h;
  return (
    <div
      style={{
        position: "absolute",
        left: "50%",
        top: "50%",
        width: card.width,
        height: card.height,
        transform: "translate(-50%, -50%)",
        overflow: "hidden",
        backgroundColor: colors.ivory,
        border: `20px solid ${colors.ivory}`,
        boxShadow: "0 60px 170px rgba(0,0,0,0.42)",
        ...style,
      }}
    >
      <Img
        src={staticFile(`photos/${photo.file}`)}
        style={{
          position: "absolute",
          width: imageWidth,
          height: imageHeight,
          left: -crop.x * imageWidth,
          top: -crop.y * imageHeight,
          maxWidth: "none",
        }}
      />
    </div>
  );
};

const Grain = () => {
  const frame = useCurrentFrame();
  const offset = (frame % 7) * 19;
  return (
    <AbsoluteFill
      style={{
        opacity: 0.07,
        mixBlendMode: "soft-light",
        backgroundImage:
          "radial-gradient(circle at 20% 10%, rgba(255,255,255,.8) 0 1px, transparent 1.8px), radial-gradient(circle at 80% 75%, rgba(0,0,0,.85) 0 1px, transparent 2px)",
        backgroundSize: "37px 41px, 53px 47px",
        backgroundPosition: `${offset}px ${offset / 2}px, ${-offset}px ${offset}px`,
      }}
    />
  );
};

const CoverArt = ({darken = 0.16}: {darken?: number}) => (
  <AbsoluteFill style={{backgroundColor: colors.blue}}>
    <Img src={staticFile("cover-art.png")} style={{width: "100%", height: "100%", objectFit: "cover"}} />
    <AbsoluteFill
      style={{
        background: `linear-gradient(180deg, rgba(3,16,24,${darken + 0.28}) 0%, rgba(3,16,24,0.04) 38%, rgba(3,16,24,${darken}) 100%)`,
      }}
    />
    <Grain />
  </AbsoluteFill>
);

export const SurrealCover: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: colors.blue, color: colors.ivory, ...editorial}}>
    <CoverArt darken={0.12} />
    <div
      style={{
        position: "absolute",
        left: 150,
        right: 150,
        top: 190,
        display: "flex",
        justifyContent: "space-between",
        fontWeight: 700,
        fontSize: 48,
        letterSpacing: "0.14em",
      }}
    >
      <span>{project.location.toUpperCase()}</span>
      <span>{photos.length} SCENES</span>
    </div>
    <div
      style={{
        position: "absolute",
        left: 140,
        top: 430,
        fontWeight: 900,
        fontSize: 300,
        lineHeight: 0.82,
        letterSpacing: "-0.075em",
        whiteSpace: "pre-line",
        textShadow: "0 18px 60px rgba(0,0,0,.25)",
      }}
    >
      {project.title.replace(" ", "\n")}
    </div>
    <div
      style={{
        position: "absolute",
        left: 150,
        right: 150,
        bottom: 190,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "flex-end",
        gap: 80,
        fontSize: 40,
        fontWeight: 700,
        letterSpacing: "0.08em",
      }}
    >
      <span>{project.subtitle.toUpperCase()}</span>
      <span style={{textAlign: "right", fontSize: 30, fontWeight: 500}}>
        ORIGINAL PHOTOGRAPHY<br />SURREAL REINTERPRETATION
      </span>
    </div>
  </AbsoluteFill>
);

const Intro = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const scale = interpolate(frame, [0, INTRO_FRAMES], [1.015, 1.055], {
    easing: Easing.bezier(0.45, 0, 0.55, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const exit = interpolate(frame, [INTRO_FRAMES - 0.35 * fps, INTRO_FRAMES], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{overflow: "hidden", backgroundColor: colors.blue}}>
      <div style={{position: "absolute", inset: -120, transform: `scale(${scale})`}}>
        <SurrealCover />
      </div>
      <AbsoluteFill style={{backgroundColor: colors.ivory, opacity: 1 - exit}} />
    </AbsoluteFill>
  );
};

const PairScene = ({photo, index}: {photo: Photo; index: number}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const crops = getCrops(photo.layout);
  const reveal = interpolate(frame, [0.5 * fps, 0.93 * fps], [0, 1], {
    easing: Easing.bezier(0.65, 0, 0.35, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const drift = interpolate(frame, [0, PAIR_FRAMES], [1, 1.022], {
    easing: Easing.bezier(0.45, 0, 0.55, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const flash = interpolate(frame, [0, 2, 5], [0.26, 0.08, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const card = getCardSize(photo, crops.but);
  const count = String(photos.length).padStart(2, "0");
  const current = String(index + 1).padStart(2, "0");
  return (
    <AbsoluteFill style={{backgroundColor: colors.ivory, color: colors.ink, ...editorial}}>
      <Img
        src={staticFile(`photos/${photo.file}`)}
        style={{
          position: "absolute",
          inset: -180,
          width: WIDTH + 360,
          height: HEIGHT + 360,
          objectFit: "cover",
          filter: "blur(88px) brightness(.48) saturate(.78)",
          transform: `scale(${drift + 0.05})`,
        }}
      />
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(243,240,232,.72), rgba(8,42,56,.08) 28%, rgba(8,42,56,.22) 78%, rgba(243,240,232,.64))",
        }}
      />
      <div style={{position: "absolute", inset: 0, transform: `scale(${drift})`}}>
        <CroppedPanel photo={photo} crop={crops.yes} />
        <div style={{position: "absolute", inset: 0, clipPath: `inset(0 ${100 - reveal * 100}% 0 0)`}}>
          <CroppedPanel photo={photo} crop={crops.but} />
        </div>
        {reveal > 0 && reveal < 1 ? (
          <div
            style={{
              position: "absolute",
              left: WIDTH / 2 - card.width / 2 + reveal * card.width - 5,
              top: HEIGHT / 2 - card.height / 2,
              width: 10,
              height: card.height,
              backgroundColor: colors.cyan,
              boxShadow: "0 0 28px rgba(35,167,169,.65)",
            }}
          />
        ) : null}
      </div>
      <div
        style={{
          position: "absolute",
          left: 130,
          top: 130,
          padding: "28px 42px 24px",
          backgroundColor: colors.ivory,
          fontSize: 112,
          fontWeight: 900,
          letterSpacing: "-0.05em",
          lineHeight: 0.9,
          boxShadow: "0 20px 80px rgba(0,0,0,.16)",
        }}
      >
        <span style={{opacity: 1 - reveal}}>YES,</span>
        <span style={{position: "absolute", left: 42, opacity: reveal}}>BUT...</span>
      </div>
      <div
        style={{
          position: "absolute",
          left: 135,
          right: 135,
          bottom: 118,
          display: "flex",
          justifyContent: "space-between",
          color: colors.ivory,
          fontSize: 34,
          fontWeight: 700,
          letterSpacing: "0.12em",
          textShadow: "0 4px 18px rgba(0,0,0,.5)",
        }}
      >
        <span>{project.location.toUpperCase()} / {reveal < 0.5 ? "ORIGINAL" : "SURREAL"}</span>
        <span>{current} / {count}</span>
      </div>
      <div style={{position: "absolute", left: 135, right: 135, bottom: 76, height: 8, backgroundColor: "rgba(243,240,232,.25)"}}>
        <div style={{width: `${((index + 1) / photos.length) * 100}%`, height: "100%", backgroundColor: colors.ivory}} />
      </div>
      <Grain />
      <AbsoluteFill style={{backgroundColor: colors.ivory, opacity: flash}} />
    </AbsoluteFill>
  );
};

const Outro = () => {
  const frame = useCurrentFrame();
  const appear = interpolate(frame, [0, 12], [0, 1], {
    easing: Easing.bezier(0.16, 1, 0.3, 1),
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  return (
    <AbsoluteFill style={{backgroundColor: colors.blue, color: colors.ivory, ...editorial}}>
      <CoverArt darken={0.3} />
      <div style={{position: "absolute", left: 150, top: 230, opacity: appear, fontSize: 56, fontWeight: 700, letterSpacing: "0.13em"}}>
        {project.location.toUpperCase()}
      </div>
      <div
        style={{
          position: "absolute",
          left: 140,
          right: 140,
          top: 500,
          opacity: appear,
          transform: `translateY(${(1 - appear) * 50}px)`,
          fontSize: 190,
          lineHeight: 0.94,
          fontWeight: 900,
          letterSpacing: "-0.06em",
          whiteSpace: "pre-line",
        }}
      >
        {project.outro.replace(/\. /g, ".\n")}
      </div>
      <div style={{position: "absolute", left: 150, bottom: 180, opacity: appear, fontSize: 38, fontWeight: 700, letterSpacing: "0.08em"}}>
        ORIGINAL PHOTOGRAPHY / SURREAL REINTERPRETATION
      </div>
    </AbsoluteFill>
  );
};

export const SurrealYesButVideo: React.FC = () => (
  <AbsoluteFill style={{backgroundColor: colors.ivory}}>
    <Sequence durationInFrames={INTRO_FRAMES} premountFor={FPS}>
      <Intro />
    </Sequence>
    {photos.map((photo, index) => (
      <Sequence
        key={photo.file}
        from={INTRO_FRAMES + index * PAIR_FRAMES}
        durationInFrames={PAIR_FRAMES}
        premountFor={FPS}
      >
        <PairScene photo={photo} index={index} />
      </Sequence>
    ))}
    <Sequence
      from={INTRO_FRAMES + photos.length * PAIR_FRAMES}
      durationInFrames={OUTRO_FRAMES}
      premountFor={FPS}
    >
      <Outro />
    </Sequence>
  </AbsoluteFill>
);
