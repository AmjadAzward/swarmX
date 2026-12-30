import { test, expect } from "@playwright/test";
test("parallel report with approval", async ({ page }) => {
  await page.addInitScript(() =>
    localStorage.setItem("workspace", "test_" + Date.now()),
  );
  await page.goto("http://127.0.0.1:3000/dashboard");
  await page.getByText("Install & open Document pulse").click();
  await page.locator("textarea").fill("Every word counts. Every word matters.");
  await page.getByText("Start execution").click();
  await expect(
    page.getByRole("button", { name: "Approve", exact: true }),
  ).toBeVisible();
  if (process.env.CAPTURE)
    await page.screenshot({ path: "../docs/command-center.png" });
  await page.getByRole("button", { name: "Approve", exact: true }).click();
  await expect(
    page.getByRole("button", { name: "Download", exact: true }),
  ).toBeVisible();
  await page.getByText("Replay", { exact: true }).click();
  await expect(page.getByRole("slider")).toBeVisible();
});
