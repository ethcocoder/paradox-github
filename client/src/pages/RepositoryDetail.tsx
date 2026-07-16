import { useState } from "react";
import { useLocation, useParams } from "wouter";
import { ArrowLeft, Code, GitBranch, Tag, History } from "lucide-react";
import GitHubHeader from "@/components/GitHubHeader";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

export default function RepositoryDetail() {
  const [, setLocation] = useLocation();
  const { id } = useParams();
  const [activeTab, setActiveTab] = useState("code");

  return (
    <div className="min-h-screen bg-[#0d1117]">
      <GitHubHeader />

      <main className="max-w-7xl mx-auto px-4 md:px-6 py-8">
        {/* Back Button */}
        <button
          onClick={() => setLocation("/dashboard")}
          className="flex items-center gap-2 text-[#58a6ff] hover:text-[#79c0ff] mb-6 transition-colors"
        >
          <ArrowLeft size={18} />
          Back to Repositories
        </button>

        {/* Repository Header */}
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-[#c9d1d9] mb-2">Repository Name</h1>
          <p className="text-[#8b949e] mb-4">Repository description goes here</p>
          <div className="flex flex-wrap gap-4">
            <Button className="bg-[#1f6feb] hover:bg-[#388bfd] text-white">
              <Code size={16} className="mr-2" />
              Clone
            </Button>
            <Button variant="outline" className="border-[#30363d] text-[#c9d1d9] hover:bg-[#21262d]">
              <GitBranch size={16} className="mr-2" />
              Branches
            </Button>
            <Button variant="outline" className="border-[#30363d] text-[#c9d1d9] hover:bg-[#21262d]">
              <Tag size={16} className="mr-2" />
              Tags
            </Button>
          </div>
        </div>

        {/* Tabs */}
        <Tabs value={activeTab} onValueChange={setActiveTab} className="w-full">
          <TabsList className="bg-[#161b22] border-b border-[#30363d] rounded-none w-full justify-start">
            <TabsTrigger
              value="code"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              <Code size={16} className="mr-2" />
              Code
            </TabsTrigger>
            <TabsTrigger
              value="issues"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              Issues
            </TabsTrigger>
            <TabsTrigger
              value="pulls"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              Pull Requests
            </TabsTrigger>
            <TabsTrigger
              value="commits"
              className="rounded-none border-b-2 border-transparent data-[state=active]:border-[#1f6feb] data-[state=active]:bg-transparent"
            >
              <History size={16} className="mr-2" />
              Commits
            </TabsTrigger>
          </TabsList>

          <TabsContent value="code" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <p className="text-[#8b949e]">File tree and README will be displayed here</p>
            </div>
          </TabsContent>

          <TabsContent value="issues" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <p className="text-[#8b949e]">Issues list will be displayed here</p>
            </div>
          </TabsContent>

          <TabsContent value="pulls" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <p className="text-[#8b949e]">Pull requests list will be displayed here</p>
            </div>
          </TabsContent>

          <TabsContent value="commits" className="mt-6">
            <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-6">
              <p className="text-[#8b949e]">Commit history will be displayed here</p>
            </div>
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}
