import {
  ArrowRight,
  ChevronDown,
  GitBranch,
  Github,
  Play,
  Sparkles,
  TerminalSquare,
} from "lucide-react";
import { ChangeEvent, FormEvent, useState } from "react";

export type LaunchPayload = {
  repository: string;
  task: string;
  branch: string;
  approval_mode: string;
};

type CommandComposerProps = {
  onLaunch: (payload: LaunchPayload) => Promise<void>;
  busy: boolean;
};

export function CommandComposer({ onLaunch, busy }: CommandComposerProps) {
  const [repository, setRepository] = useState("forgepilot/sample-repo");
  const [branch, setBranch] = useState("main");
  const [task, setTask] = useState(
    "Review the payment retry workflow for correctness and security, then generate regression tests before release.",
  );
  const [manual, setManual] = useState(true);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    await onLaunch({
      repository,
      task,
      branch,
      approval_mode: manual ? "manual" : "auto",
    });
  }

  return (
    <section className="composer">
      <div className="composerTop">
        <div>
          <span className="eyebrow">NEW ENGINEERING RUN</span>
          <h1>What should the agent team investigate?</h1>
          <p>
            Repository-aware review with checkpointed execution, policy gates,
            and full traces.
          </p>
        </div>
        <div className="modePill">
          <Sparkles size={15} /> multi-agent
        </div>
      </div>

      <form onSubmit={submit}>
        <div className="repoRow">
          <label>
            <Github size={16} />
            <input
              value={repository}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                setRepository(event.target.value)
              }
              aria-label="Repository"
            />
            <ChevronDown size={15} />
          </label>
          <label>
            <GitBranch size={15} />
            <input
              value={branch}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                setBranch(event.target.value)
              }
              aria-label="Branch"
            />
          </label>
        </div>

        <div className="promptBox">
          <TerminalSquare size={19} />
          <textarea
            value={task}
            onChange={(event: ChangeEvent<HTMLTextAreaElement>) =>
              setTask(event.target.value)
            }
            rows={3}
            aria-label="Engineering task"
          />
          <button type="submit" disabled={busy || task.length < 10}>
            {busy ? (
              <>
                <span className="buttonSpinner" /> Running
              </>
            ) : (
              <>
                <Play size={15} /> Launch review <ArrowRight size={15} />
              </>
            )}
          </button>
        </div>

        <div className="composerOptions">
          <div className="agentChips">
            <span className="selected">Code review</span>
            <span className="selected">Security</span>
            <span className="selected">Test generation</span>
            <span>+ MCP tools</span>
          </div>
          <label className="toggle">
            <input
              type="checkbox"
              checked={manual}
              onChange={(event: ChangeEvent<HTMLInputElement>) =>
                setManual(event.target.checked)
              }
            />
            <i />
            <span>Human approval gate</span>
          </label>
        </div>
      </form>
    </section>
  );
}
