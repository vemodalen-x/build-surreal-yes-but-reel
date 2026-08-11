import "./index.css";
import {Composition, Still} from "remotion";
import {
  FPS,
  HEIGHT,
  SurrealCover,
  SurrealYesButVideo,
  TOTAL_FRAMES,
  WIDTH,
} from "./Composition";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="SurrealYesBut4K"
        component={SurrealYesButVideo}
        durationInFrames={TOTAL_FRAMES}
        fps={FPS}
        width={WIDTH}
        height={HEIGHT}
      />
      <Still
        id="SurrealYesButCover4K"
        component={SurrealCover}
        width={WIDTH}
        height={HEIGHT}
      />
    </>
  );
};
