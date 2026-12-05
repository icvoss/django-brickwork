// bwCompare: the before/after compare frame (docs/components/compare.md).
//
// Public shape (semver-public, BR-BW-JS-004/005):
//   Alpine.data("bwCompare", ...) with no config
//   state   none exposed; the position lives in the DOM as the range's value
//           and the root's --bw-compare-position custom property
//   event   bw:compare (detail { position }), a bubbling CustomEvent from the
//           component root after each change (optional convention, never
//           load-bearing, BR-BW-HTMX-004)
//
// DOM contract (_compare.html renders the floor, BR-BW-HTMX-006):
//
//   <figure class="bw-compare" x-data="bwCompare()"
//           style="--bw-compare-position: 50">
//     <div class="bw-compare__stage">
//       <img class="bw-compare__before"> <img class="bw-compare__after">
//       <input class="bw-compare__range" type="range" min="0" max="100">
//
// No-JS floor: the frame rests at the authored position and both images are
// visible either side of the divider. The range is a real native control, so
// pointer, touch and arrow keys all move it; this module only mirrors its
// value into the custom property the CSS clips with.

export default function compare() {
  return {
    init() {
      const range = this.$el.querySelector(".bw-compare__range");
      if (!range) return;
      const sync = () => {
        const position = Math.min(100, Math.max(0, Number(range.value) || 0));
        this.$el.style.setProperty("--bw-compare-position", String(position));
        this.$el.dispatchEvent(new CustomEvent("bw:compare", { bubbles: true, detail: { position } }));
      };
      range.addEventListener("input", sync);
      sync();
    },
  };
}
