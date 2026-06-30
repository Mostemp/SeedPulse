import { useEffect, useState } from 'react';
import axios from 'axios';
import { Users, Sprout, ShoppingCart, MessageCircle, Activity } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

export const Dashboard = () => {
  const { user } = useAuth();
  const [stats, setStats] = useState({ users: 0, farmers: 0, orders: 0, queries: 0 });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await axios.get('http://localhost:5001/api/admin/stats');
        setStats(res.data);
      } catch (err) {
        console.error('Failed to fetch stats', err);
      } finally {
        setLoading(false);
      }
    };
    fetchStats();
  }, []);

  const StatCard = ({ title, value, icon: Icon, color }) => (
    <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-100 flex items-center justify-between">
      <div>
        <p className="text-gray-500 text-sm font-medium mb-1">{title}</p>
        <h3 className="text-3xl font-bold text-gray-800">{loading ? '-' : value}</h3>
      </div>
      <div className={`p-4 rounded-full ${color}`}>
        <Icon size={24} className="text-white" />
      </div>
    </div>
  );

  return (
    <div className="p-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-800">Welcome back, {user?.name}</h1>
          <p className="text-gray-500 mt-1">Here is what's happening across SeedPulse today.</p>
        </div>
        <div className="flex items-center gap-2 bg-green-50 text-green-700 px-4 py-2 rounded-lg font-medium">
          <Activity size={20} />
          <span>System Status: Healthy</span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <StatCard title="Total Staff Users" value={stats.users} icon={Users} color="bg-blue-500" />
        <StatCard title="Registered Farmers" value={stats.farmers} icon={Sprout} color="bg-green-500" />
        <StatCard title="Active Orders" value={stats.orders} icon={ShoppingCart} color="bg-orange-500" />
        <StatCard title="AI Chat Queries" value={stats.queries} icon={MessageCircle} color="bg-purple-500" />
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6">
        <h3 className="text-xl font-bold text-gray-800 mb-4">Recent Activity (Mock)</h3>
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="flex items-center gap-4 p-4 hover:bg-gray-50 rounded-lg transition">
              <div className="w-2 h-2 rounded-full bg-green-500"></div>
              <div>
                <p className="text-gray-800 font-medium">New customer registration</p>
                <p className="text-gray-500 text-sm">A new farmer registered from Mashonaland East.</p>
              </div>
              <span className="ml-auto text-gray-400 text-sm">2 hours ago</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
