import { AuthForm } from "@/components/auth/auth-form";
import { AuthShell } from "@/components/auth/auth-shell";

export default function ResetPasswordPage() {
  return <AuthShell mode="update"><AuthForm mode="update" /></AuthShell>;
}
