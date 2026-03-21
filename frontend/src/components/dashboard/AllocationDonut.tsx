import React, { useMemo } from 'react';
import type { Position } from '../../api/client';
import { transformHoldings } from '../../utils/allocation';
import { formatIlsParts } from '../../utils/currencyFormat';
import { CurrencyPartsText } from '../shared/CurrencyPartsText';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

interface AllocationDonutProps {
  positions: Position[];
}

const COLORS = [
  '#00ffc2',
  '#3b82f6',
  '#8b5cf6',
  '#ec4899',
  '#f97316',
  '#eab308',
  '#22c55e',
  '#06b6d4',
  '#f43f5e',
  '#a855f7',
  '#4b5563',
];

type SliceRow = { name: string; value: number };

interface AllocationTooltipProps {
  active?: boolean;
  payload?: ReadonlyArray<{ payload?: SliceRow }>;
}

function AllocationTooltip({ active, payload }: AllocationTooltipProps) {
  if (!active || !payload?.length) return null;
  const row = payload[0].payload as SliceRow;
  const v = Number(row.value);
  return (
    <div className="allocation-tooltip-plain">
      {row.name}: <CurrencyPartsText parts={formatIlsParts(v, { maximumFractionDigits: 0 })} />
    </div>
  );
}

const AllocationDonut: React.FC<AllocationDonutProps> = ({ positions }) => {
  const data = useMemo(() => transformHoldings(positions), [positions]);

  if (data.length === 0) {
    return (
      <div className="card chart-card empty">
        <h3>Asset Allocation</h3>
        <div className="empty-state">No holdings data available</div>
      </div>
    );
  }

  return (
    <div className="card chart-card">
      <h3>Asset Allocation</h3>
      <div className="allocation-chart-wrap">
        <ResponsiveContainer width="100%" height={300}>
          <PieChart style={{ outline: 'none' }}>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={100}
              paddingAngle={5}
              dataKey="value"
              stroke="none"
              style={{ outline: 'none' }}
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip content={<AllocationTooltip />} />
            <Legend layout="vertical" align="right" verticalAlign="middle" wrapperStyle={{ paddingLeft: '20px', color: '#e0e0e0' }} />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default AllocationDonut;
