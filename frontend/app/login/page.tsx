import type { Metadata } from "next";

import { AuthForm } from "@/components/AuthForm";

export const metadata: Metadata = {
  title: "Log in · Scale to a Million",
};

export default function LoginPage() {
  return (
    <main className="flex flex-1 items-start justify-center px-4 py-16">
      <AuthForm mode="login" />
    </main>
  );
}
