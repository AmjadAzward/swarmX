import { test, expect } from "@playwright/test";
test("revise a workflow input and compare the new run", async ({ page }) => {
  const workspace = "iteration_" + Date.now();
  await page.addInitScript(
    (id) => localStorage.setItem("workspace", id),
    workspace,
  );
  await page.goto("http://127.0.0.1:3000/dashboard");
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await page.getByText("Install & open Document pulse").click();
  await page.locator("input[type=file]").setInputFiles({
    name: "notes.txt",
    mimeType: "text/plain",
    buffer: Buffer.from("Every word counts."),
  });
  await expect(page.locator("textarea")).toHaveValue("Every word counts.");
  await button("Start execution").click();
  await button("Approve").click();
  await button("Edit and rerun").click();
  await expect(page.locator("textarea")).toHaveValue("Every word counts.");
  await page.locator("textarea").fill("Every word counts twice.");
  await expect(button("Start execution")).toBeDisabled();
  await button("Preview plan").click();
  await button("Start execution").click();
  await button("Approve").click();
  await button("Compare runs").click();
  await expect(page.getByText(/Inputs differ/)).toBeVisible();
  await expect(page.locator(".distinct").first()).toBeVisible();
  const download = page.waitForEvent("download");
  await button("Download ZIP").click();
  expect((await download).suggestedFilename()).toMatch(/^swarmx-.*\.zip$/);
  await page.goto("http://127.0.0.1:3000/executions");
  await page
    .getByRole("combobox", { name: "Status", exact: true })
    .selectOption("completed");
  await page.getByPlaceholder(/Search name/).fill("twice");
  await expect(page.getByText("1 of 2 recent executions")).toBeVisible();
  await button("Clear filters").click();
  await expect(page.getByText("2 of 2 recent executions")).toBeVisible();
});
