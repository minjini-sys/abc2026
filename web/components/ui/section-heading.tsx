export function SectionHeading({
  eyebrow,
  title,
  gradientWord,
  subtitle,
}: {
  eyebrow?: string;
  title: string;
  gradientWord?: string;
  subtitle?: string;
}) {
  return (
    <div className="mb-8">
      {eyebrow && (
        <p className="mb-2 font-mono text-xs font-medium tracking-wide text-[var(--muted-foreground)]">
          {eyebrow}
        </p>
      )}
      <h1
        className="font-extrabold tracking-tight text-[var(--foreground)]"
        style={{ fontSize: "clamp(1.75rem, 5vw, 2.75rem)", lineHeight: 1.15 }}
      >
        {title} {gradientWord && <span className="gradient-text">{gradientWord}</span>}
      </h1>
      {subtitle && <p className="mt-3 max-w-lg text-[15px] leading-relaxed text-[var(--muted-foreground)]">{subtitle}</p>}
    </div>
  );
}
