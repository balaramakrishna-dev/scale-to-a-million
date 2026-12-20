import { avatarColor, initials } from "@/lib/format";

type AvatarProps = {
  name: string;
  size?: "sm" | "md";
};

const SIZES = {
  sm: "h-9 w-9 text-sm",
  md: "h-11 w-11 text-base",
};

export function Avatar({ name, size = "md" }: AvatarProps) {
  const color = name.trim() ? avatarColor(name) : "bg-zinc-300 dark:bg-zinc-700";

  return (
    <div
      aria-hidden="true"
      className={`${SIZES[size]} ${color} flex shrink-0 select-none items-center justify-center rounded-full font-semibold text-white`}
    >
      {initials(name)}
    </div>
  );
}
