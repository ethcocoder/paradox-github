import { useState, useEffect } from "react";
import { useLocation } from "wouter";
import { Star, GitFork, Eye, Clock, Zap } from "lucide-react";
import GitHubHeader from "@/components/GitHubHeader";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/contexts/AuthContext";
import { apiClient } from "@/lib/api";

interface Repository {
  id: number;
  name: string;
  full_name: string;
  description: string | null;
  language: string | null;
  stars: number;
  forks: number;
  watchers: number;
  is_private: boolean;
  synced_at: string | null;
  sync_status: string;
}

export default function Dashboard() {
  const [, setLocation] = useLocation();
  const { isAuthenticated, loading: authLoading } = useAuth();
  const [repositories, setRepositories] = useState<Repository[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncStatus, setSyncStatus] = useState<Record<string, number>>({});

  useEffect(() => {
    if (!isAuthenticated || authLoading) return;
    fetchRepositories();
  }, [isAuthenticated, authLoading]);

  const fetchRepositories = async () => {
    try {
      setLoading(true);
      const data = await apiClient.listRepositories();
      setRepositories(data.items || []);
      
      // Calculate sync status counts
      const counts: Record<string, number> = {
        success: 0,
        pending: 0,
        in_progress: 0,
        failed: 0,
      };
      data.items?.forEach((repo: Repository) => {
        counts[repo.sync_status] = (counts[repo.sync_status] || 0) + 1;
      });
      setSyncStatus(counts);
    } catch (error) {
      console.error("Failed to fetch repositories:", error);
    } finally {
      setLoading(false);
    }
  };

  const handleSyncAll = async () => {
    try {
      await apiClient.syncRepositoriesFromGitHub();
      await fetchRepositories();
    } catch (error) {
      console.error("Sync failed:", error);
    }
  };

  if (!isAuthenticated && !authLoading) {
    setLocation("/");
    return null;
  }

  return (
    <div className="min-h-screen bg-[#0d1117]">
      <GitHubHeader />

      <main className="max-w-7xl mx-auto px-4 md:px-6 py-8">
        {/* Header Section */}
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold text-[#c9d1d9] mb-2">Your Repositories</h1>
            <p className="text-[#8b949e]">Manage and sync your GitHub repositories</p>
          </div>
          <div className="flex gap-2">
            <Button
              onClick={handleSyncAll}
              disabled={loading}
              className="bg-[#1f6feb] hover:bg-[#388bfd] text-white font-medium disabled:opacity-50"
            >
              <Zap size={16} className="mr-2" />
              Sync All
            </Button>
            <Button
              variant="outline"
              className="border-[#30363d] text-[#c9d1d9] hover:bg-[#21262d]"
            >
              Settings
            </Button>
          </div>
        </div>

        {/* Sync Status Summary */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Total", value: repositories.length, color: "text-[#c9d1d9]" },
            { label: "Synced", value: syncStatus.success || 0, color: "text-[#3fb950]" },
            { label: "Pending", value: syncStatus.pending || 0, color: "text-[#d29922]" },
            { label: "Failed", value: syncStatus.failed || 0, color: "text-[#f85149]" },
          ].map((stat) => (
            <div
              key={stat.label}
              className="bg-[#161b22] border border-[#30363d] rounded-lg p-4"
            >
              <p className="text-[#8b949e] text-sm mb-1">{stat.label}</p>
              <p className={`text-2xl font-bold ${stat.color}`}>{stat.value}</p>
            </div>
          ))}
        </div>

        {/* Repositories List */}
        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block">
              <div className="w-8 h-8 border-2 border-[#30363d] border-t-[#1f6feb] rounded-full animate-spin"></div>
            </div>
          </div>
        ) : repositories.length === 0 ? (
          <div className="bg-[#161b22] border border-[#30363d] rounded-lg p-12 text-center">
            <p className="text-[#8b949e] mb-4">No repositories found</p>
            <Button
              onClick={() => {
                // TODO: Trigger sync from GitHub
                console.log("Fetching repositories from GitHub...");
              }}
              className="bg-[#1f6feb] hover:bg-[#388bfd] text-white"
            >
              Fetch from GitHub
            </Button>
          </div>
        ) : (
          <div className="space-y-3">
            {repositories.map((repo) => (
              <div
                key={repo.id}
                onClick={() => setLocation(`/repositories/${repo.id}`)}
                className="bg-[#161b22] border border-[#30363d] rounded-lg p-4 hover:border-[#1f6feb] hover:shadow-lg transition-all cursor-pointer group"
              >
                <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
                  {/* Left Side */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-2">
                      <h3 className="text-[#58a6ff] hover:underline font-semibold text-lg truncate group-hover:text-[#79c0ff]">
                        {repo.name}
                      </h3>
                      {repo.is_private && (
                        <span className="bg-[#21262d] text-[#8b949e] text-xs px-2 py-1 rounded border border-[#30363d]">
                          Private
                        </span>
                      )}
                    </div>
                    {repo.description && (
                      <p className="text-[#8b949e] text-sm mb-3 line-clamp-2">{repo.description}</p>
                    )}
                    <div className="flex flex-wrap gap-4 text-sm text-[#8b949e]">
                      {repo.language && (
                        <span className="flex items-center gap-1">
                          <span className="w-3 h-3 bg-[#1f6feb] rounded-full"></span>
                          {repo.language}
                        </span>
                      )}
                      <span className="flex items-center gap-1">
                        <Star size={14} />
                        {repo.stars}
                      </span>
                      <span className="flex items-center gap-1">
                        <GitFork size={14} />
                        {repo.forks}
                      </span>
                      <span className="flex items-center gap-1">
                        <Eye size={14} />
                        {repo.watchers}
                      </span>
                    </div>
                  </div>

                  {/* Right Side - Status */}
                  <div className="flex items-center gap-4 md:justify-end">
                    <div className="text-right">
                      <div className="text-xs text-[#8b949e] mb-1">
                        {repo.synced_at ? (
                          <span className="flex items-center gap-1 justify-end">
                            <Clock size={12} />
                            {new Date(repo.synced_at).toLocaleDateString()}
                          </span>
                        ) : (
                          <span>Never synced</span>
                        )}
                      </div>
                      <span
                        className={`inline-block px-3 py-1 rounded text-xs font-medium ${
                          repo.sync_status === "success"
                            ? "bg-[#238636] text-white"
                            : repo.sync_status === "in_progress"
                              ? "bg-[#d29922] text-white"
                              : repo.sync_status === "failed"
                                ? "bg-[#da3633] text-white"
                                : "bg-[#21262d] text-[#8b949e]"
                        }`}
                      >
                        {repo.sync_status}
                      </span>
                    </div>
                    <Button
                      onClick={(e) => {
                        e.stopPropagation();
                        // TODO: Trigger sync for this repo
                        console.log(`Syncing ${repo.name}...`);
                      }}
                      variant="outline"
                      size="sm"
                      className="border-[#30363d] text-[#c9d1d9] hover:bg-[#21262d]"
                    >
                      <Zap size={14} />
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}
