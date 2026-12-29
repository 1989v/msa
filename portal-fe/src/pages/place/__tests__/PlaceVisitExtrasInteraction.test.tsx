import { describe, it, expect, vi, afterEach } from "vitest";
import {
  render,
  screen,
  fireEvent,
  waitFor,
  cleanup,
} from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import type { Attraction } from "../../../api/placeApi";
import PlaceVisitExtras from "../PlaceVisitExtras";
vi.mock("../tour3d/catalogue", () => ({ matchingSite: () => null }));
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});
describe("visit extras request boundaries", () => {
  it("makes no requests before interaction and only reads local parking after selection", async () => {
    const fetcher = vi.fn(async (url: string) => ({
      ok: true,
      json: async () =>
        url.endsWith("manifest.json")
          ? { parkingShards: ["375-1270"] }
          : [
              [
                "one",
                37.5,
                127,
                "Test parking",
                "",
                "",
                "무료",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "",
                "2026-12-01",
                "",
              ],
            ],
    }));
    vi.stubGlobal("fetch", fetcher);
    const attraction = {
      id: "test",
      latitude: 37.5,
      longitude: 127,
      title: "Test",
    } as Attraction;
    render(
      <QueryClientProvider
        client={
          new QueryClient({ defaultOptions: { queries: { retry: false } } })
        }
      >
        <PlaceVisitExtras attraction={attraction} lang="en" />
      </QueryClientProvider>,
    );
    expect(fetcher).not.toHaveBeenCalled();
    fireEvent.click(screen.getByText("Plan your visit"));
    fireEvent.click(
      screen.getByRole("button", { name: "Find nearby parking" }),
    );
    await waitFor(() =>
      expect(screen.getByText("Test parking")).toBeInTheDocument(),
    );
    expect(fetcher.mock.calls.map((c) => c[0])).toEqual([
      "/place-visit/manifest.json",
      "/place-visit/parking/375-1270.json",
    ]);
  });
});

it("pages trails and mounts only one requested route preview", async () => {
  const list = Array.from({ length: 25 }, (_, i) => ({
    id: `route${i}`,
    name: `Trail ${i}`,
    region: "부산",
    km: "2",
    minutes: "30",
    updated: "20261229",
    gpx: "https://www.durunubi.kr/route.gpx",
  }));
  const fetcher = vi.fn(async (url: string) => ({
    ok: true,
    json: async () =>
      url.endsWith("trails.json")
        ? list
        : [
            [37, 127],
            [37.1, 127.01],
          ],
  }));
  vi.stubGlobal("fetch", fetcher);
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={client}>
      <PlaceVisitExtras
        attraction={{ id: "x", title: "X" } as Attraction}
        lang="en"
      />
    </QueryClientProvider>,
  );
  fireEvent.click(screen.getByText("Plan your visit"));
  const disclosure = screen
    .getByText("Find a walking trail by region")
    .closest("details")!;
  disclosure.open = true;
  fireEvent(disclosure, new Event("toggle"));
  await waitFor(() =>
    expect(
      screen.getAllByRole("button", { name: "Preview route" }),
    ).toHaveLength(12),
  );
  expect(
    client
      .getQueryCache()
      .getAll()
      .filter((q) => q.queryKey[0] === "local-trail-route"),
  ).toHaveLength(0);
  fireEvent.click(screen.getAllByRole("button", { name: "Preview route" })[0]);
  await waitFor(() =>
    expect(
      screen.getByRole("img", { name: "Simplified route, north up" }),
    ).toBeInTheDocument(),
  );
  fireEvent.click(screen.getAllByRole("button", { name: "Preview route" })[0]);
  await waitFor(() =>
    expect(
      screen.getAllByRole("img", { name: "Simplified route, north up" }),
    ).toHaveLength(1),
  );
  expect(
    client
      .getQueryCache()
      .getAll()
      .filter(
        (q) =>
          q.queryKey[0] === "local-trail-route" && q.getObserversCount() > 0,
      ),
  ).toHaveLength(1);
  fireEvent.click(screen.getByRole("button", { name: "Show more trails" }));
  expect(screen.getAllByRole("button", { name: "Preview route" })).toHaveLength(
    23,
  );
  fireEvent.change(screen.getByRole("textbox"), {
    target: { value: "no match" },
  });
  expect(
    screen.getByText("No matching trails. Try a Korean region name."),
  ).toBeInTheDocument();
});
