import Image from "next/image";

export function Logo() {
  return (
    <div className="logoWrap">
      <Image src="/forgepilot-mark.svg" alt="ForgePilot" width={42} height={42} priority />
      <div>
        <strong>ForgePilot</strong>
        <span>ENGINEERING INTELLIGENCE</span>
      </div>
    </div>
  );
}
