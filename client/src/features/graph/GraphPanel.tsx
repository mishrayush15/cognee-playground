import '@xyflow/react/dist/style.css'
import { Background, Controls, MiniMap, ReactFlow } from '@xyflow/react'
import { Panel } from '../../components/Panel'
import type { GraphPreview } from '../../types'

type Props = {
  graph: GraphPreview
}

export function GraphPanel({ graph }: Props) {
  return (
    <Panel title="Knowledge Graph" eyebrow="Derived preview">
      <div className="graph-canvas">
        <ReactFlow
          nodes={graph.nodes}
          edges={graph.edges}
          fitView
          minZoom={0.35}
          proOptions={{ hideAttribution: true }}
        >
          <Background color="#2f3b4f" gap={22} />
          <MiniMap pannable zoomable nodeColor="#31d0aa" maskColor="rgba(5, 8, 16, 0.72)" />
          <Controls />
        </ReactFlow>
      </div>
    </Panel>
  )
}
