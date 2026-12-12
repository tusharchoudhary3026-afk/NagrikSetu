import { liquidMetalFragmentShader, ShaderMount } from "@paper-design/shaders";
import { Sparkles } from "lucide-react";
import type React from "react";
import { useEffect, useMemo, useRef, useState } from "react";
import { cn } from "@/lib/utils";
import "@/components/ui/liquid-metal-button.css";

interface LiquidMetalButtonProps {
  label?: string;
  onClick?: () => void;
  viewMode?: "text" | "icon";
  className?: string;
  theme?: "light" | "dark";
}

export function LiquidMetalButton({
  label = "Get Started",
  onClick,
  viewMode = "text",
  className,
  theme,
}: LiquidMetalButtonProps) {
  const [isHovered, setIsHovered] = useState(false);
  const [isPressed, setIsPressed] = useState(false);
  const [ripples, setRipples] = useState<Array<{ x: number; y: number; id: number }>>([]);
  const shaderRef = useRef<HTMLDivElement>(null);
  const shaderMount = useRef<InstanceType<typeof ShaderMount> | null>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);
  const rippleId = useRef(0);
  const hoveredRef = useRef(false);

  const dimensions = useMemo(
    () => viewMode === "icon"
      ? { width: 46, height: 46, innerWidth: 42, innerHeight: 42, shaderWidth: 46, shaderHeight: 46 }
      : { width: 142, height: 46, innerWidth: 138, innerHeight: 42, shaderWidth: 142, shaderHeight: 46 },
    [viewMode],
  );

  useEffect(() => {
    if (!shaderRef.current) return;

    try {
      shaderMount.current?.dispose();
      shaderMount.current = new ShaderMount(
        shaderRef.current,
        liquidMetalFragmentShader,
        {
          u_repetition: 4,
          u_softness: 0.5,
          u_shiftRed: 0.3,
          u_shiftBlue: 0.3,
          u_distortion: 0,
          u_contour: 0,
          u_angle: 45,
          u_scale: 8,
          u_shape: 1,
          u_offsetX: 0.1,
          u_offsetY: -0.1,
        },
        undefined,
        0.6,
      );
    } catch (error) {
      console.error("Failed to initialize the liquid-metal button shader.", error);
    }

    return () => {
      shaderMount.current?.dispose();
      shaderMount.current = null;
    };
  }, []);

  const handleClick = (event: React.MouseEvent<HTMLButtonElement>) => {
    shaderMount.current?.setSpeed?.(2.4);
    window.setTimeout(() => shaderMount.current?.setSpeed?.(hoveredRef.current ? 1 : 0.6), 300);

    const bounds = buttonRef.current?.getBoundingClientRect();
    if (bounds) {
      const ripple = { x: event.clientX - bounds.left, y: event.clientY - bounds.top, id: rippleId.current++ };
      setRipples((previous) => [...previous, ripple]);
      window.setTimeout(() => setRipples((previous) => previous.filter((item) => item.id !== ripple.id)), 600);
    }

    onClick?.();
  };

  return (
    <div className={cn("liquid-metal-button", theme && `liquid-metal-button--${theme}`, className)} style={{ width: dimensions.width, height: dimensions.height }}>
      <div className="liquid-metal-button__perspective">
        <div className="liquid-metal-button__surface" style={{ transform: `translateZ(10px) ${isPressed ? "translateY(1px) scale(.98)" : ""}` }}>
          <div className="liquid-metal-button__inner" style={{ width: dimensions.innerWidth, height: dimensions.innerHeight, boxShadow: isPressed ? "inset 0 2px 4px #0006" : "none" }} />
        </div>
        <div className={cn("liquid-metal-button__metal", isHovered && "liquid-metal-button__metal--hover", isPressed && "liquid-metal-button__metal--pressed")}>
          <div className="liquid-metal-button__shader" ref={shaderRef} style={{ width: dimensions.shaderWidth, height: dimensions.shaderHeight }} />
        </div>
        <div className="liquid-metal-button__label" aria-hidden="true">
          {viewMode === "icon" ? <Sparkles size={16} /> : <span>{label}</span>}
        </div>
        <button
          ref={buttonRef}
          type="button"
          className="liquid-metal-button__hit-area"
          aria-label={label}
          onClick={handleClick}
          onMouseEnter={() => { hoveredRef.current = true; setIsHovered(true); shaderMount.current?.setSpeed?.(1); }}
          onMouseLeave={() => { hoveredRef.current = false; setIsHovered(false); setIsPressed(false); shaderMount.current?.setSpeed?.(0.6); }}
          onMouseDown={() => setIsPressed(true)}
          onMouseUp={() => setIsPressed(false)}
        >
          {ripples.map((ripple) => (
            <span key={ripple.id} className="liquid-metal-button__ripple" style={{ left: ripple.x, top: ripple.y }} />
          ))}
        </button>
      </div>
    </div>
  );
}
