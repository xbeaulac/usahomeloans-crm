import { select, zoom, type ZoomBehavior } from "d3";
import type { D3ZoomEvent, Selection } from "d3";
import { curveBasis } from "d3-shape";
import {
  addNodePos,
  DefaultGraph,
  getNodeX,
  getNodeY,
  graphNodeToLineNode,
  mkArrowHead,
  setSvgElementColor,
} from "./graph-types";
import type {
  Graph,
  GraphLink,
  GraphNode,
  GraphNodePos,
  SvgNodeLinkSelection,
} from "./graph-types";
import { multiAttr } from "./utils";

export type SfnDiagramDirection = "horizontal" | "vertical";

export interface SfnDiagramOpts {
  width?: number;
  height?: number;
  direction?: SfnDiagramDirection;
  container?: string;
}

export class SfnDiagram {
  nodeSize: number = 180;
  width: number = 600;
  height: number = 700;
  direction: SfnDiagramDirection = "vertical";

  idToNode: Map<string, GraphNode> = new Map<string, GraphNode>();
  idToLink: Map<string, GraphLink> = new Map<string, GraphLink>();
  svg: Selection<SVGElement, any, HTMLElement, any> | undefined;
  bg: Selection<SVGGElement, any, HTMLElement, any> | undefined;
  linkLayer: Selection<SVGGElement, any, HTMLElement, any> | undefined;
  nodeLayer: Selection<SVGGElement, any, HTMLElement, any> | undefined;
  labelLayer: Selection<SVGGElement, any, HTMLElement, any> | undefined;
  graph: Graph = { ...DefaultGraph };
  container: string = "#graph";
  panzoom: ZoomBehavior<SVGElement, unknown> | undefined;
  zoomLevel: number = 0.8;

  constructor(opts?: SfnDiagramOpts) {
    if (opts) {
      if (opts.width) {
        this.width = opts.width;
      }
      if (opts.height) {
        this.height = opts.height;
      }
      if (opts.direction) {
        this.direction = opts.direction;
      }
      if (opts.container) {
        this.container = opts.container;
      }
    }
    // console.log('sfn opts', opts);
    this.createSvg(this.container);
  }

  viewBox(): string {
    return [
      Math.floor(-this.width / 2),
      Math.floor(-this.height / 2),
      this.width,
      this.height,
    ].join(" ");
  }

  createSvg(container?: string): Selection<SVGElement, any, HTMLElement, any> {
    // console.log('createSvg');

    this.svg = select<HTMLElement, any>(container || "#graph")
      .append<SVGElement>("svg")
      .attr("viewBox", this.viewBox());

    const defs = this.svg.append<SVGDefsElement>("defs");
    mkArrowHead("arrowhead", defs);

    // this.svg.append('svg:defs')
    //     .append('svg:marker')
    //     .attr('id', 'arrow')
    //     .attr('markerWidth', '14')
    //     .attr('markerHeight', '14')
    //     .attr('refX', '0')
    //     .attr('refY', '3')
    //     .attr('orient', 'auto')
    //     .attr('markerUnits', 'strokeWidth')
    //     .attr('stroke-width', '13')
    //     .append('svg:path').attr('d', 'M0,0 L0,6 L9,3 z').attr('fill', 'red');

    this.bg = this.svg.append<SVGGElement>("g").attr("id", "bg");
    this.linkLayer = this.bg.append<SVGGElement>("g").attr("id", "links");
    this.nodeLayer = this.bg.append<SVGGElement>("g").attr("id", "nodes");
    this.labelLayer = this.bg.append<SVGGElement>("g").attr("id", "labels");

    this.panzoom = zoom<SVGElement, unknown>().on(
      "zoom",
      (event: D3ZoomEvent<any, any>): void => {
        this.bg?.attr("transform", event.transform.toString());
      }
    );
    this.svg.call(this.panzoom.scaleTo, this.zoomLevel);
    // this.svg.call(panzoom);

    return this.svg;
  }

  zoomIn() {
    if (!this.panzoom) return;
    this.zoomLevel *= 0.9;
    this.svg?.call(this.panzoom.scaleTo, this.zoomLevel);
  }

  zoomOut() {
    if (!this.panzoom) return;
    this.zoomLevel *= 1.1;
    this.svg?.call(this.panzoom.scaleTo, this.zoomLevel);
  }

  clearSvg(): void {
    // console.log('clearSvg');
    if (this.svg && this.svg.empty && !this.svg.empty()) {
      // this.svg.selectAll('*').remove();
      this.svg.remove();
      this.createSvg(this.container);
    }
  }

  changeLayout(): void {
    // console.log('changeLayout');

    if (!this.svg) {
      return;
    }
    multiAttr(this.svg, {
      viewBox: this.viewBox(),
      width: this.width,
      height: this.height,
    });
  }

  initGraph(graph: Graph) {
    if (!this.nodeLayer || !this.labelLayer || !this.linkLayer) {
      return;
    }
    this.clearSvg();
    this.graph = graph;

    this.idToNode.clear();
    this.idToLink.clear();
    this.graph.nodes.forEach((d, i) => {
      this.idToNode.set(d.id, d);
      d.x = this.direction === "horizontal" ? -600 + i * 100 : 0;
      d.y = this.direction === "horizontal" ? 0 : -350 + i * 100;
    });
    this.graph.links.forEach((d) => {
      this.idToLink.set(d.id, d);
      d.source.links?.add(d);
      d.target.links?.add(d);
    });
    // console.log(this.graph);

    const nodeSel: Selection<SVGRectElement, GraphNode, SVGGElement, any> =
      this.nodeLayer
        .selectAll<SVGRectElement, GraphNode>("circle")
        .data(this.graph.nodes)
        .join(
          (enter) => {
            const n = enter
              .append<SVGRectElement>("rect")
              .attr("x", (d) =>
                this.direction === "horizontal"
                  ? getNodeX(d) - 30
                  : getNodeX(d) - this.nodeSize / 2
              )
              .attr("y", (d) =>
                this.direction === "horizontal"
                  ? -this.nodeSize / 2
                  : getNodeY(d) - 30
              )
              .attr(
                "width",
                this.direction === "horizontal" ? 60 : this.nodeSize
              )
              .attr(
                "height",
                this.direction === "horizontal" ? this.nodeSize : 60
              )
              .attr("rx", 10)
              .classed("node", true)
              .classed("taskStart", (d) => d.metaType === "Start")
              .classed("taskEnd", (d) => d.metaType === "End")
              .classed("taskStateCurrent", (d) => d.current)
              .classed("taskStateUnknown", (d) => d.state === "Unknown")
              .classed("taskStateSuccess", (d) => d.state === "Success");

            n.append<SVGTextElement>("title").text((d) => d.id);
            return n;
          },
          (update) => {
            return update.call((n) =>
              setSvgElementColor(n as unknown as SvgNodeLinkSelection)
            );
          },
          (exit) =>
            exit
              .each((d: GraphNode) => {
                d.el = undefined;
                // console.log('exit', d);
              })
              .remove()
        )
        .each(function (d: GraphNode): void {
          d.el = select<SVGRectElement, GraphNode>(this);
          d.el?.select<SVGTextElement>("title").text((td) => td.id);
          // console.log('merged', d);
        });

    const textSel: Selection<SVGTextElement, GraphNode, SVGGElement, any> =
      this.labelLayer
        .selectAll<SVGTextElement, GraphNode>("text")
        .data(this.graph.nodes)
        .join(
          (enter) => {
            return enter
              .append<SVGTextElement>("text")
              .classed("label", true)
              .attr(
                "transform",
                (d) =>
                  `translate(${getNodeX(d)}, ${getNodeY(d)}) rotate(${
                    this.direction === "horizontal" ? 90 : 0
                  })`
              )
              .call((n) =>
                setSvgElementColor(n as unknown as SvgNodeLinkSelection)
              );
          },
          (update) => {
            return update.call((n) =>
              setSvgElementColor(n as unknown as SvgNodeLinkSelection)
            );
          },
          (exit) => exit.remove()
        )
        .text((d) => d.label || d.id)
        .each(function (d: GraphNode): void {
          d.labelEl = select<SVGTextElement, GraphNode>(this);
        });

    graphNodeToLineNode.curve(curveBasis);

    const linkSel: Selection<SVGPathElement, GraphLink, SVGGElement, any> =
      this.linkLayer
        .selectAll<SVGPathElement, GraphLink>("path")
        .data(this.graph.links)
        .join(
          (enter) => {
            return enter
              .append<SVGPathElement>("path")
              .classed("connector", true)
              .call((n) =>
                setSvgElementColor(n as unknown as SvgNodeLinkSelection)
              );
          },
          (update) => {
            return update.call((n) =>
              setSvgElementColor(n as unknown as SvgNodeLinkSelection)
            );
          },
          (exit) =>
            exit
              .each((d: GraphLink) => {
                d.el = undefined;
              })
              .remove()
        )
        .each(function (d: GraphLink): void {
          d.el = select<SVGPathElement, GraphLink>(this);
        })
        .attr("d", (d) => {
          const points: GraphNodePos[] = [];
          points.push(addNodePos(d.source, { x: 0, y: 0 }));
          if (this.direction === "horizontal") {
            if (d.type === "spline") {
              points.push(addNodePos(d.source, { x: 0, y: this.nodeSize }));
              points.push(
                addNodePos(d.target, {
                  x: 0,
                  y: this.nodeSize / 2 + 20,
                })
              );
              points.push(
                addNodePos(d.target, {
                  x: 0,
                  y: this.nodeSize / 2 + 10,
                })
              );
            } else {
              const srcX = getNodeX(d.source);
              const tarX = getNodeX(d.target);

              points.push({
                x: tarX + (srcX < tarX ? -45 : 30),
                y: 0,
              });
            }
          } else {
            if (d.type === "spline") {
              points.push(addNodePos(d.source, { x: this.nodeSize, y: 0 }));
              points.push(
                addNodePos(d.target, {
                  x: this.nodeSize / 2 + 20,
                  y: 0,
                })
              );
              points.push(
                addNodePos(d.target, {
                  x: this.nodeSize / 2 + 10,
                  y: 0,
                })
              );
            } else {
              const srcY = getNodeY(d.source);
              const tarY = getNodeY(d.target);
              points.push({
                x: 0,
                y: tarY + (srcY < tarY ? -45 : 30),
              });
            }
          }
          return graphNodeToLineNode(points);
        });
  }
}
