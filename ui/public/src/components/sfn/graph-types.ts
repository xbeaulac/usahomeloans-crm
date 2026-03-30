import type { InvoiceSfnDto, sfn_state } from "@/types/general";
import { type Selection, line } from "d3";
import { multiAttr } from "./utils";
import type { AtLeast } from "./utils";

/**
 * colors that can be used in SVG
 */
export type svgColors =
  | ""
  | "white"
  | "black"
  | "grey"
  | "red"
  | "orange"
  | "yellow"
  | "green"
  | "blue"
  | "ltblue"
  | "purple";

export interface GraphNodePos {
  x: number;
  y: number;
}

export type NodeType = "node";

export type NodeMetaType = "" | "Start" | "End" | "Choice" | "Task" | "Wait";

export type TaskState = "" | "Success" | "Failed" | "Unknown";

export interface GraphNode extends GraphNodePos {
  id: string;
  label: string;
  color: svgColors;
  el?:
    | Selection<SVGRectElement, GraphNode, SVGGElement | null | any, any>
    | undefined;
  labelEl?:
    | Selection<SVGTextElement, GraphNode, SVGGElement | null | any, any>
    | undefined;
  links?: Set<GraphLink>;
  type: NodeType;
  metaType: NodeMetaType;
  state: TaskState;
  current: boolean;
}

export type GraphNodes = GraphNode[];

export interface GraphLink {
  id: string;
  color: svgColors;
  source: GraphNode;
  target: GraphNode;
  el:
    | Selection<SVGPathElement, GraphLink, SVGGElement | null | any, any>
    | undefined;
  labelEl:
    | Selection<SVGTextElement, GraphLink, SVGGElement | null | any, any>
    | undefined;
  type: GraphLinkType;
  metaType: LinkMetaType;
}

export type GraphLinkType = "connector" | "spline";

export type LinkMetaType = "" | "connection";

export type GraphLinks = GraphLink[];

export interface Graph {
  nodes: GraphNodes;
  links: GraphLinks;
}

export const DefaultGraph: Graph = {
  nodes: [],
  links: [],
};

/***
 * Gets the x coordinate for a node. Using fx || x || 0
 * @param d
 */
export const getNodeX = (d: GraphNodePos | undefined) => (d ? d.x || 0 : 0);
/***
 * Gets the y coordinate for a node. Using fy || y || 0
 * @param d
 */
export const getNodeY = (d: GraphNodePos | undefined) => (d ? d.y || 0 : 0);

/***
 * Add position d1 to d2 and return new object
 * @param d1
 * @param d2
 */
export const addNodePos = (d1: GraphNodePos, d2: GraphNodePos) => ({
  x: getNodeX(d1) + getNodeX(d2),
  y: getNodeY(d1) + getNodeY(d2),
});

/***
 * Create a default simulation node with option to override default values using params object
 * @param params
 */
export const mkNode = (params: Partial<GraphNode>): GraphNode => {
  return {
    id: "",
    label: "",
    color: "black",
    el: undefined,
    labelEl: undefined,
    links: new Set<GraphLink>(),
    type: "node",
    metaType: "",
    current: false,
    x: 0,
    y: 0,
    state: "Unknown",
    ...params,
  };
};

/***
 * Create default simulation link  with option to override default values using params object.
 * @param params Must specify source,target and metaType, additional overrides can be specified.
 * @param type is connector or spline. Default spline
 */
export const mkLink = (
  params: AtLeast<GraphLink, "source" | "target" | "metaType">,
  type: GraphLinkType = "connector"
): GraphLink => {
  return {
    id: `${
      typeof params.source !== "object" ? params.source : params.source.id
    }->${typeof params.target !== "object" ? params.target : params.target.id}`,
    color: "",
    el: undefined,
    labelEl: undefined,
    type: type,
    ...params,
  };
};

export const graphNodeToLineNode = line<GraphNodePos>(
  (d) => getNodeX(d),
  (d) => getNodeY(d)
);
export type SvgNodeLinkSelection = Selection<
  SVGElement,
  GraphNode | GraphLink,
  SVGGElement,
  any
>;
export const setSvgElementColor = (sel: SvgNodeLinkSelection): void => {
  sel
    .classed("colorBlack", (d) => d.color === "black")
    .classed("colorWhite", (d) => d.color === "white")
    .classed("colorRed", (d) => d.color === "red")
    .classed("colorGreen", (d) => d.color === "green")
    .classed("colorBlue", (d) => d.color === "blue")
    .classed("colorLtBlue", (d) => d.color === "ltblue")
    .classed("colorPurple", (d) => d.color === "purple")
    .classed("colorOrange", (d) => d.color === "orange")
    .classed("colorYellow", (d) => d.color === "yellow");
};

export const mkArrowHead = (
  id: string,
  defs: Selection<SVGDefsElement, any, HTMLElement, any>
) => {
  const arrowAttrs = {
    id,
    viewBox: "-0 -5 10 10",
    refX: 3,
    refY: 0,
    orient: "auto",
    markerWidth: 14,
    markerHeight: 14,
    xoverflow: "visible",
    markerUnits: "userSpaceOnUse",
  };
  return multiAttr(
    multiAttr(defs.append<SVGMarkerElement>("marker"), { ...arrowAttrs })
      .append("svg:path")
      .style("stroke", "none"),
    {
      d: "M 0,-5 L 10 ,0 L 0,5",
    }
  );
};

export const dataToSfnGraph = (sfn: InvoiceSfnDto): Graph => {
  const graph: Graph = { nodes: [], links: [] };

  const idToNode: Map<string, GraphNode> = new Map<string, GraphNode>();
  const idToLink: Map<string, GraphLink> = new Map<string, GraphLink>();
  const startingTaskName = sfn.fn_desc.definition.StartAt;
  const stateNames = [
    "Start",
    ...Object.keys(sfn.fn_desc.definition.States),
    "End",
  ];
  let node: GraphNode | undefined;
  let lastNode: GraphNode | undefined;
  let link: GraphLink;

  // add start node
  node = mkNode({
    id: "Start",
    label: "Start",
    metaType: "Start",
  });
  graph.nodes.push(node);
  idToNode.set(node.id, node);

  let stateName = startingTaskName;
  let state: sfn_state | undefined = sfn.fn_desc.definition.States[stateName];
  // follow normal state path
  while (state) {
    node = mkNode({
      id: stateName,
      label: stateName,
      metaType: state.Type as NodeMetaType,
    });
    graph.nodes.push(node);
    idToNode.set(node.id, node);
    if ("Next" in state) {
      stateName = state.Next;
      state = sfn.fn_desc.definition.States[stateName];
    } else if ("Default" in state) {
      stateName = state.Default;
      state = sfn.fn_desc.definition.States[stateName];
    } else {
      state = undefined;
    }
  }
  // look for choice states and ensure we load their nodes
  for (const sn in sfn.fn_desc.definition.States) {
    state = sfn.fn_desc.definition.States[sn];
    if (state && "Choices" in state) {
      lastNode = idToNode.get(sn);
      if (!lastNode) continue;
      for (const choice of state.Choices) {
        if (!("Next" in choice)) {
          continue;
        }
        stateName = choice["Next"];
        if (idToNode.get(stateName)) {
          console.log("choice item already created", choice["Next"]);
          continue;
        }
        node = mkNode({
          id: stateName,
          label: stateName,
          metaType: sfn.fn_desc.definition.States[stateName]
            .Type as NodeMetaType,
        });
        graph.nodes.push(node);
        idToNode.set(node.id, node);
      }
    }
  }

  // add end node
  node = mkNode({
    id: "End",
    label: "End",
    metaType: "End",
  });
  graph.nodes.push(node);
  idToNode.set(node.id, node);

  // hook start node to starting task
  lastNode = idToNode.get("Start");
  if (!lastNode) {
    throw new Error("Cant find start node");
  }
  node = idToNode.get(startingTaskName);
  if (!node) {
    throw new Error("Cant find starting node");
  }
  link = mkLink({
    source: lastNode,
    target: node,
    metaType: "connection",
  });
  graph.links.push(link);
  idToLink.set(link.id, link);

  for (const stateName of stateNames) {
    if (stateName === "Start" || stateName === "End") {
      continue;
    }
    lastNode = idToNode.get(stateName);
    if (!lastNode) {
      continue;
    }
    const state = sfn.fn_desc.definition.States[stateName];
    if (!state) {
      console.error("State not found", stateName);
    }
    node = undefined;
    if ("Next" in state) {
      node = idToNode.get(state.Next);
    }
    if (!node && "Default" in state) {
      node = idToNode.get(state.Default);
    }
    if (!node && state.Type === "Succeed") {
      node = idToNode.get("End");
    }
    if (!node) {
      continue;
    }
    link = mkLink({
      source: lastNode,
      target: node,
      metaType: "connection",
    });
    graph.links.push(link);
    idToLink.set(link.id, link);
    if ("Choices" in state) {
      for (const choice of state.Choices) {
        node = idToNode.get(choice.Next);
        if (!node) {
          console.log("node not found for choice", choice.Next);
          continue;
        }
        link = mkLink(
          {
            source: lastNode,
            target: node,
            metaType: "connection",
          },
          "spline"
        );
        graph.links.push(link);
        idToLink.set(link.id, link);
      }
    }
  }

  let currState: any;
  let currNode: GraphNode | undefined;
  // console.log(stateNames);
  for (const hi of sfn.exec_history) {
    // @ts-ignore
    const detailsKey = Object.keys(hi).filter(
      (k) => k.endsWith("EventDetails") && hi[k].name
    );
    // console.log({detailsKey});
    if (!detailsKey || !detailsKey.length) {
      continue;
    }
    // @ts-ignore
    const state = hi[detailsKey[0]];
    node = idToNode.get(state.name);
    if (!currState) {
      if (node) {
        node.state = "Success";
        currNode = node;
      }
      currState = state;
      if (node && sfn.exec_desc.status === "RUNNING") {
        node.current = true;
      }
    }
    if (node) {
      node.state = "Success";
    }
  }
  return graph;
};
