import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export const TrendLineChart = ({
  data,
}: {
  data: Array<{ date: string; transactions: number; high_anomaly_transactions: number }>;
}) => {
  return (
    <div className="h-72 w-full">
      <ResponsiveContainer>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" stroke="#d6deea" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip />
          <Line type="monotone" dataKey="transactions" stroke="#12345e" strokeWidth={2} dot={false} />
          <Line
            type="monotone"
            dataKey="high_anomaly_transactions"
            stroke="#c1782c"
            strokeWidth={2}
            dot={false}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};
