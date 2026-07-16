import { useState } from "react";
import { Activity, CheckCircle, AlertCircle, Clock } from "lucide-react";
import GitHubHeader from "@/components/GitHubHeader";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export default function SyncStatus() {
  const [activeTab, setActiveTab] = useState("overview");

  return (
    <div className="min-h-screen bg-[#0d1117]">
      <GitHubHeader />

      <main className="max-w-7xl mx-auto px-4 md:px-6 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-[#c9d1d9] mb-2">Sync Status</h1>
          <p className="text-[#8b949e]">Monitor and manage repository synchronization</p>
        </div>

        {/* Status Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
          {[
            {
              label: "Last Sync",
              value: "2 hours ago",
              icon: Clock,
              color: "text-[#8b949e]",
            },
            {
              label: "Synced",
              value: "12",
              icon: CheckCircle,
              color: "text-[#3fb950]",
            },
            {
              label: "Pending",
              value: "3",
              icon: Activity,
              color: "text-[#d29922]",
            },
            {
              label: "Failed",
              value: "0",
              icon: AlertCircle,
              color: "text-[#f85149]",
            },
          ].map((stat) => {
            const Icon = stat.icon;
            return (
              <div
                key={stat.label}
                className="bg-[#161b22] border border-[#30363d] rounded-lg p-4"
              >
                <div className="flex items-center gap-3 mb-2">
                  <Icon size={20} className={stat.color} />
                  <p className="text-[#8b949e] text-sm">{stat.label}</p>
                </div>
                <p className="text-2xl font-bold text-[#c9d1d9]">{stat.value}</p>
              </div>
            );
          })}
        </div>

        {/* Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="bg-[#161b22] border-b border-[#30363d] rounded-none w-full justify-start">
            <TabsTrigger
              value="overview"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              Overview
            </TabsTrigger>
            <TabsTrigger
              value="logs"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              Sync Logs
            </TabsTrigger>
            <TabsTrigger
              value="schedule"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              Schedule
            </TabsTrigger>
          </TabsList>

          <TabsContent value="overview" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <h3 className="text-lg font-semibold text-[#c9d1d9] mb-4">Repository Sync Status</h3>
              <div className="space-y-3">
                {/* Empty State */}
                <div className="text-center py-12">
                  <Activity size={48} className="mx-auto text-[#8b949e] mb-4 opacity-50" />
                  <p className="text-[#8b949e]">No sync data available</p>
                </div>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="logs" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <h3 className="text-lg font-semibold text-[#c9d1d9] mb-4">Sync Logs</h3>
              <div className="space-y-3">
                {/* Empty State */}
                <div className="text-center py-12">
                  <Clock size={48} className="mx-auto text-[#8b949e] mb-4 opacity-50" />
                  <p className="text-[#8b949e]">No sync logs available</p>
                </div>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="schedule" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <h3 className="text-lg font-semibold text-[#c9d1d9] mb-4">Sync Schedule</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-[#c9d1d9] text-sm font-medium mb-2">
                    Sync Interval (hours)
                  </label>
                  <select className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2 text-[#c9d1d9] focus:outline-none focus:border-[#1f6feb]">
                    <option value="1">Every 1 hour</option>
                    <option value="3">Every 3 hours</option>
                    <option value="6" selected>
                      Every 6 hours
                    </option>
                    <option value="12">Every 12 hours</option>
                    <option value="24">Every 24 hours</option>
                  </select>
                </div>
                <div>
                  <label className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      defaultChecked
                      className="w-4 h-4 bg-[#0d1117] border border-[#30363d] rounded cursor-pointer"
                    />
                    <span className="text-[#c9d1d9] text-sm">Enable automatic syncing</span>
                  </label>
                </div>
                <Button className="bg-[#1f6feb] hover:bg-[#388bfd] text-white w-full">
                  Save Schedule
                </Button>
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
