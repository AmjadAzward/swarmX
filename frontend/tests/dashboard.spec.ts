import { test, expect } from "@playwright/test";
const base = "http://127.0.0.1:3000/";
test("review an outstanding run from a saved dashboard selection", async ({
  page,
  request,
}) => {
  const workspace = "dashboard_" + Date.now();
  await page.addInitScript(
    (id) => localStorage.setItem("workspace", id),
    workspace,
  );
  const headers = { "X-Workspace": workspace };
  const api = "http://127.0.0.1:8000/api/v1/";
  const seed = await request.post(api + "seed", { headers, data: {} });
  const flow = await seed.json();
  const other = await request.post(api + "workflows", {
    headers,
    data: { name: "Second workflow", tasks: flow.tasks, tools: flow.tools },
  });
  expect(other.ok()).toBeTruthy();
  const button = (name: string) =>
    page.getByRole("button", { name, exact: true });
  await page.goto(base + "dashboard");
  const choice = page.getByRole("combobox", { name: "Workflow" });
  await choice.selectOption(flow.id);
  await page.reload();
  await expect(choice).toHaveValue(flow.id);
  await button("Run workflow").click();
  await page.locator("textarea").fill("Dashboard review test");
  await button("Start execution").click();
  await expect(button("Approve")).toBeVisible();
  await page.goto(base + "dashboard");
  await expect(page.getByText("Awaiting review · 1")).toBeVisible();
  await button("View all").click();
  await page.locator(".inbox .entry").click();
  await button("Approve").click();
  await expect(button("Download ZIP")).toBeVisible();
  await page.goto(base + "approvals");
  await expect(
    page.getByText("No approvals waiting for review."),
  ).toBeVisible();
});

test("test settings before connecting and protect an open workspace", async ({
  page,
}) => {
  const workspace = "settings_" + Date.now();
  await page.addInitScript((id) => {
    if (!localStorage.getItem("workspace"))
      localStorage.setItem("workspace", id);
  }, workspace);
  await page.goto(base + "settings");
  const field = page.getByLabel("Local workspace");
  await field.fill("bad name");
  await page.getByText("Test connection").click();
  await expect(page.locator("form").getByRole("alert")).toContainText(
    "workspace",
  );
  await field.fill("preview");
  await page.getByText("Test connection").click();
  await expect(page.getByRole("status")).toContainText("Connected to preview");
  expect(await page.evaluate(() => localStorage.getItem("workspace"))).toBe(
    workspace,
  );
  await page.getByText("Check system").click();
  await expect(page.getByText("Available memory")).toBeVisible({
    timeout: 12000,
  });
  await page.evaluate(() => localStorage.setItem("workspace", "different"));
  const req = page.waitForRequest(
    (r) =>
      r.url().endsWith("/dashboard") &&
      r.method() === "GET" &&
      r.url().includes(":8000/"),
  );
  await page
    .getByRole("button", { name: "Dashboard", exact: true })
    .first()
    .click();
  expect((await req).headers()["x-workspace"]).toEqual(workspace);
});
