import { fireEvent, render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import CafePopover from "../CafePopover";

describe("viewport-safe option sheets", () => {
  it.each([320, 390, 1280])(
    "makes edge-anchored size and brand choices reachable at %ipx",
    (width) => {
      const originalWidth = window.innerWidth;
      Object.defineProperty(window, "innerWidth", {
        configurable: true,
        value: width,
      });
      try {
        const select = vi.fn();
        render(
          <div className="cafe-page">
            <div style={{ width: 80 }}>
              <CafePopover label="사이즈">
                {(close) => (
                  <button
                    onClick={() => {
                      select("Tall");
                      close();
                    }}
                  >
                    Tall(톨) · 큰 사이즈
                  </button>
                )}
              </CafePopover>
              <CafePopover label="브랜드">
                {() => <button>아주 긴 이름을 가진 카페 브랜드</button>}
              </CafePopover>
            </div>
          </div>,
        );
        const size = screen.getByRole("button", { name: "사이즈" });
        size.focus();
        fireEvent.click(size);
        const dialog = screen.getByRole("dialog", { name: "사이즈" });
        expect(dialog.parentElement).toHaveClass("cafe-sheet-backdrop");
        expect(document.querySelector(".cafe-popover-panel")).toBeNull();
        expect(screen.getAllByRole("dialog")).toHaveLength(1);
        fireEvent.click(
          within(dialog).getByRole("button", { name: "Tall(톨) · 큰 사이즈" }),
        );
        expect(select).toHaveBeenCalledWith("Tall");
        expect(screen.queryByRole("dialog")).not.toBeInTheDocument();
        expect(size).toHaveFocus();
        const brand = screen.getByRole("button", { name: "브랜드" });
        brand.focus();
        fireEvent.click(brand);
        const brandDialog = screen.getByRole("dialog", { name: "브랜드" });
        expect(
          within(brandDialog).getByRole("button", {
            name: "아주 긴 이름을 가진 카페 브랜드",
          }),
        ).toBeInTheDocument();
        fireEvent.keyDown(brandDialog, { key: "Escape" });
        expect(brand).toHaveFocus();
        expect(brand).toHaveAttribute("aria-expanded", "false");
      } finally {
        Object.defineProperty(window, "innerWidth", {
          configurable: true,
          value: originalWidth,
        });
      }
    },
  );
});
