export default function StatCard({ icon, label, value, trend, trendUp = true }) {
  return (
    <div className="card text-center">
      <div className="flex justify-center mb-3">
        <div className="bg-primary-500 bg-opacity-20 p-3 rounded-lg">
          {icon}
        </div>
      </div>
      <p className="text-gray-400 text-sm mb-2">{label}</p>
      <p className="text-3xl font-bold mb-2">{value}</p>
      {trend && (
        <p className={`text-sm font-semibold ${trendUp ? 'text-success-500' : 'text-danger-500'}`}>
          {trendUp ? '↑' : '↓'} {trend}
        </p>
      )}
    </div>
  );
}
