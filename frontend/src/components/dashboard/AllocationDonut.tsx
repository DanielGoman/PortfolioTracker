import React, { useMemo } from 'react';
import type { Position } from '../../api/client';
import { transformHoldings } from '../../utils/allocation';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

interface AllocationDonutProps {
  positions: Position[];
}

const COLORS = [
  '#00ffc2', // Mint (Primary)
  '#3b82f6', // Blue
  '#8b5cf6', // Purple
  '#ec4899', // Pink
  '#f97316', // Orange
  '#eab308', // Yellow
  '#22c55e', // Green
  '#06b6d4', // Cyan
  '#f43f5e', // Red
  '#a855f7', // Indigo
  '#4b5563'  // Gray (Other)
];

const AllocationDonut: React.FC<AllocationDonutProps> = ({ positions }) => {
  const data = useMemo(() => transformHoldings(positions), [positions]);

  const formatCurrency = (val: number) => 
    new Intl.NumberFormat('he-IL', { style: 'currency', currency: 'ILS', maximumFractionDigits: 0 }).format(val);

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
      <div style={{ width: '100%', height: 300 }}>
        <ResponsiveContainer>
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
            <Tooltip 
              formatter={(value: any) => [formatCurrency(Number(value)), 'Value']}
              contentStyle={{ backgroundColor: '#242424', borderColor: '#333', color: '#e0e0e0' }}
            />
            <Legend 
              layout="vertical" 
              align="right" 
              verticalAlign="middle"
              wrapperStyle={{ paddingLeft: '20px', color: '#e0e0e0' }}
            />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default AllocationDonut;
