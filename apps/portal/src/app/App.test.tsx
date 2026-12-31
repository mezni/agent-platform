import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import App from "./App";

describe("App shell", () => {
  it("renders the dark workspace sidebar and light workspace shell", () => {
    render(<App />);

    expect(screen.getByLabelText("Main navigation")).toBeInTheDocument();
    expect(screen.getByText("agent platform")).toBeInTheDocument();
    expect(screen.getByText("Overview")).toBeInTheDocument();
    expect(screen.getByLabelText("Workspace content")).toBeInTheDocument();
  });
});
