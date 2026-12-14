 
"use client";

import { useState } from "react";
import { onboardingSchema } from "@/lib/onboarding-schema";

type OnboardingFormProps = {
  initialName: string;
  initialAccountType: "business" | "agency";
};

const goals = [
  "Grow my business",
  "Improve marketing",
  "Increase sales",
  "Understand my customers",
  "Automate workflows",
  "Improve reporting",
];

export function OnboardingForm({
  initialName,
  initialAccountType,
}: OnboardingFormProps) {
  const [values, setValues] = useState({
    fullName: initialName ?? "",
    businessName: "",
    accountType: initialAccountType,
    businessType: "",
    businessSize: "solo",
    ecommercePlatform: "",
    countryCode: "",
    currencyCode: "",
  });

  const [selectedGoals, setSelectedGoals] = useState<string[]>([]);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function updateValue(
    field: keyof typeof values,
    value: string
  ) {
    setValues((current) => ({
      ...current,
      [field]: value,
    }));
  }

  function toggleGoal(goal: string) {
    setSelectedGoals((current) =>
      current.includes(goal)
        ? current.filter((item) => item !== goal)
        : [...current, goal]
    );
  }

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");

    const parsed = onboardingSchema.safeParse({
      ...values,
      goals: selectedGoals,
    });

    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? "Please check your information.");
      return;
    }

    setBusy(true);

    try {
      const response = await fetch("/api/onboarding", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(parsed.data),
      });

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.error ?? "Workspace setup could not be saved."
        );
      }

      window.location.href = "/dashboard";
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Workspace setup could not be saved. Please try again."
      );
      setBusy(false);
    }
  }

  return (
    <form onSubmit={submit} className="space-y-6">
      <div>
        <label htmlFor="fullName">Your name</label>
        <input
          id="fullName"
          value={values.fullName}
          onChange={(event) => updateValue("fullName", event.target.value)}
          required
        />
      </div>

      <div>
        <label htmlFor="businessName">Business name</label>
        <input
          id="businessName"
          value={values.businessName}
          onChange={(event) => updateValue("businessName", event.target.value)}
          required
        />
      </div>

      <div>
        <label htmlFor="accountType">Account type</label>
        <select
          id="accountType"
          value={values.accountType}
          onChange={(event) => updateValue("accountType", event.target.value)}
        >
          <option value="business">Business</option>
          <option value="agency">Agency</option>
        </select>
      </div>

      <div>
        <label htmlFor="businessType">Business type</label>
        <input
          id="businessType"
          value={values.businessType}
          onChange={(event) => updateValue("businessType", event.target.value)}
          required
        />
      </div>

      <div>
        <label htmlFor="businessSize">Business size</label>
        <select
          id="businessSize"
          value={values.businessSize}
          onChange={(event) => updateValue("businessSize", event.target.value)}
        >
          <option value="solo">Solo</option>
          <option value="2-10">2–10</option>
          <option value="11-50">11–50</option>
          <option value="51-200">51–200</option>
          <option value="201+">201+</option>
        </select>
      </div>

      <div>
        <label htmlFor="ecommercePlatform">E-commerce platform (optional)</label>
        <input
          id="ecommercePlatform"
          value={values.ecommercePlatform}
          onChange={(event) =>
            updateValue("ecommercePlatform", event.target.value)
          }
        />
      </div>

      <div>
        <label htmlFor="countryCode">Country code (optional)</label>
        <input
          id="countryCode"
          value={values.countryCode}
          onChange={(event) => updateValue("countryCode", event.target.value)}
          maxLength={2}
        />
      </div>

      <div>
        <label htmlFor="currencyCode">Currency code (optional)</label>
        <input
          id="currencyCode"
          value={values.currencyCode}
          onChange={(event) => updateValue("currencyCode", event.target.value)}
          maxLength={3}
        />
      </div>

      <div>
        <p>What are your goals?</p>
        <div className="grid gap-2">
          {goals.map((goal) => (
            <label key={goal} className="flex items-center gap-2">
              <input
                type="checkbox"
                checked={selectedGoals.includes(goal)}
                onChange={() => toggleGoal(goal)}
              />
              {goal}
            </label>
          ))}
        </div>
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      <button type="submit" disabled={busy}>
        {busy ? "Saving..." : "Complete setup"}
      </button>
    </form>
  );
}
