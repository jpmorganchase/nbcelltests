import "isomorphic-fetch";

import { CelltestsWidget } from "../src/widget";

describe("Cell Tests Save", () => {
  test.each(["markdown", "raw"])("preserves saved tests on a %s cell", type => {
    const metadata = new Map([["tests", ["assert x\n"]]]);
    const widget = Object.create(CelltestsWidget.prototype);
    widget.currentActiveCell = {
      model: { type, deleteMetadata: metadata.delete.bind(metadata), setMetadata: metadata.set.bind(metadata) },
    };
    widget.setIndicatorNonCode = jest.fn();

    widget.saveTestsForActiveCell();

    expect(metadata.get("tests")).toEqual(["assert x\n"]);
  });
});
