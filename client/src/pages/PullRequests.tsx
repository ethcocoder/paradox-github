import { useState } from "react";
import { GitPullRequest, Check, X } from "lucide-react";
import GitHubHeader from "@/components/GitHubHeader";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export default function PullRequests() {
  const [activeTab, setActiveTab] = useState("open");

  return (
    <div className="min-h-screen bg-[#0d1117]">
      <GitHubHeader />

      <main className="max-w-7xl mx-auto px-4 md:px-6 py-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-[#c9d1d9] mb-2">Pull Requests</h1>
          <p className="text-[#8b949e]">Review and manage pull requests across your repositories</p>
        </div>

        {/* Filters */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="flex-1">
            <input
              type="text"
              placeholder="Search pull requests..."
              className="w-full bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2 text-[#c9d1d9] placeholder-[#8b949e] focus:outline-none focus:border-[#1f6feb]"
            />
          </div>
          <select className="bg-[#0d1117] border border-[#30363d] rounded-lg px-4 py-2 text-[#c9d1d9] focus:outline-none focus:border-[#1f6feb]">
            <option>All Repositories</option>
          </select>
        </div>

        {/* Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="bg-[#161b22] border-b border-[#30363d] rounded-none w-full justify-start">
            <TabsTrigger
              value="open"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent flex items-center gap-2"
            >
              <GitPullRequest size={16} />
              Open
            </TabsTrigger>
            <TabsTrigger
              value="closed"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent flex items-center gap-2"
            >
              <X size={16} />
              Closed
            </TabsTrigger>
            <TabsTrigger
              value="merged"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent flex items-center gap-2"
            >
              <Check size={16} />
              Merged
            </TabsTrigger>
          </TabsList>

          <TabsContent value="open" className="mt-6">
            <div className="space-y-3">
              {/* Empty State */}
              <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-12 text-center">
                <GitPullRequest size={48} className="mx-auto text-[#8b949e] mb-4 opacity-50" />
                <p className="text-[#8b949e]">No open pull requests found</p>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="closed" className="mt-6">
            <div className="space-y-3">
              {/* Empty State */}
              <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-12 text-center">
                <X size={48} className="mx-auto text-[#8b949e] mb-4 opacity-50" />
                <p className="text-[#8b949e]">No closed pull requests found</p>
              </div>
            </div>
          </TabsContent>

          <TabsContent value="merged" className="mt-6">
            <div className="space-y-3">
              {/* Empty State */}
              <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-12 text-center">
                <Check size={48} className="mx-auto text-[#8b949e] mb-4 opacity-50" />
                <p className="text-[#8b949e]">No merged pull requests found</p>
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
