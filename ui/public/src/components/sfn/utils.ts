import type { BaseType, Selection } from "d3";

// remove \r and replace \n with <br/>
export const nl2br = (str: string): string => {
  return (str || "").trim().replace(/\r?\n/g, "<br/>");
};
export const copyToClipboard = (str: string): void => {
  const el = document.createElement("textarea");
  el.value = str;
  el.setAttribute("readonly", "");
  el.style.position = "absolute";
  el.style.left = "-9999px";
  document.body.appendChild(el);
  let sel = document.getSelection();
  const selected = sel && sel.rangeCount > 0 ? sel.getRangeAt(0) : false;
  el.select();
  document.execCommand("copy");
  document.body.removeChild(el);
  if (selected) {
    sel = document.getSelection();
    if (sel) {
      sel.removeAllRanges();
      sel.addRange(selected);
    }
  }
};
export const woot = () => console.log("WOOT");
// TODO check date object corner case
export const deepEquals = (x: any, y: any): boolean => {
  if (x === y) {
    return true; // if both x and y are null or undefined and exactly the same
  } else if (!(x instanceof Object) || !(y instanceof Object)) {
    return false; // if they are not strictly equal, they both need to be Objects
  } else if (x.constructor !== y.constructor) {
    // they must have the exact same prototype chain, the closest we can do is
    // test their constructor.
    return false;
  } else {
    for (const p in x) {
      if (!x.hasOwnProperty(p)) {
        continue; // other properties were tested using x.constructor === y.constructor
      }
      if (!y.hasOwnProperty(p)) {
        return false; // allows to compare x[ p ] and y[ p ] when set to undefined
      }
      if (x[p] === y[p]) {
        continue; // if they have the same strict value or identity then they are equal
      }
      if (typeof x[p] !== "object") {
        return false; // Numbers, Strings, Functions, Booleans must be strictly equal
      }
      if (!deepEquals(x[p], y[p])) {
        return false;
      }
    }
    for (const p in y) {
      if (y.hasOwnProperty(p) && !x.hasOwnProperty(p)) {
        return false;
      }
    }
    return true;
  }
};

export const isObject = (obj: any): boolean =>
  obj === Object(obj) &&
  Object.prototype.toString.call(obj) !== "[object Array]";

export const multiAttr = <
  GElement extends BaseType,
  Datum,
  PElement extends BaseType,
  PDatum
>(
  selection: Selection<GElement, Datum, PElement, PDatum>,
  attrs: object
): Selection<GElement, Datum, PElement, PDatum> => {
  Object.keys(attrs).forEach((key) => {
    // @ts-ignore
    selection.attr(key, attrs[key]);
  });
  return selection;
};

// TODO fix any params
export function copyStylesInline(destinationNode: any, sourceNode: any): void {
  const containerElements = ["svg", "g"];
  for (let cd = 0; cd < destinationNode.childNodes.length; cd++) {
    const child = destinationNode.childNodes[cd];
    if (containerElements.indexOf(child.tagName) !== -1) {
      copyStylesInline(child, sourceNode.childNodes[cd]);
      continue;
    }
    const style =
      sourceNode.childNodes[cd].currentStyle ||
      window.getComputedStyle(sourceNode.childNodes[cd]);
    if (style === "undefined" || style == null) {
      continue;
    }
    for (const item of style) {
      child.style.setProperty(item, style.getPropertyValue(item));
    }
  }
}

// all logging should go through this so it can be redirected if needed
export const logIt = (
  level: "info" | "warn" | "error",
  ...args: any[]
): void => {
  try {
    let anyObjects = false;
    for (const a of args) {
      if (typeof a === "object") {
        anyObjects = true;
      }
    }
    if (anyObjects) {
      console[level](
        args.length > 1
          ? JSON.stringify(args, null, 2)
          : JSON.stringify(args[0], null, 2)
      );
    } else {
      console[level](...args);
    }
  } catch (ex) {
    console[level](...args);
  }
};

export type AtLeast<T, K extends keyof T> = Partial<T> & Pick<T, K>;
