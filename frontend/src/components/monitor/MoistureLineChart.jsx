import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts'
import { format, parseISO } from 'date-fns'

const MoistureLineChart = ({ data }) => {
  if (!data || data.length === 0) {
    return (
      <div className="flex items-center justify-center h-64 text-gray-500">
        No data available
      </div>
    )
  }

  // Format data for chart
  const chartData = data.map(item => ({
    time: format(parseISO(item.timestamp), 'HH:mm'),
    moisture: item.value
  }))

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      return (
        <div className="bg-white p-3 rounded-lg shadow-lg border border-gray-200">
          <p className="text-caption text-gray-600">{payload[0].payload.time}</p>
          <p className="text-body font-bold text-primary">
            {payload[0].value}% Moisture
          </p>
        </div>
      )
    }
    return null
  }

  return (
    <ResponsiveContainer width="100%" height={300}>
      <LineChart data={chartData} margin={{ top: 5, right: 10, left: -20, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
        <XAxis
          dataKey="time"
          stroke="#6b7280"
          style={{ fontSize: '14px' }}
        />
        <YAxis
          stroke="#6b7280"
          style={{ fontSize: '14px' }}
          domain={[0, 100]}
        />
        <Tooltip content={<CustomTooltip />} />
        
        {/* Threshold lines */}
        <ReferenceLine y={30} stroke="#ef4444" strokeDasharray="3 3" label={{ value: 'Low', position: 'right', fill: '#ef4444' }} />
        <ReferenceLine y={60} stroke="#10b981" strokeDasharray="3 3" label={{ value: 'Optimal', position: 'right', fill: '#10b981' }} />
        
        <Line
          type="monotone"
          dataKey="moisture"
          stroke="#10b981"
          strokeWidth={3}
          dot={{ fill: '#10b981', r: 4 }}
          activeDot={{ r: 6 }}
        />
      </LineChart>
    </ResponsiveContainer>
  )
}

export default MoistureLineChart
