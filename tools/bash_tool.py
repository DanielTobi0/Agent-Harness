import queue
import subprocess
import threading

from langchain_core.tools import tool

_SENTINEL = "<<BASH_EOF_SENTINEL>>"
_TIMEOUT = 10


class BashSession:
    def __init__(self, cwd: str | None = None):
        self.process = subprocess.Popen(
            ["/bin/bash"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=0,
            cwd=cwd,
        )
        self._output_queue: queue.Queue[str] = queue.Queue()
        self._start_reader()

    def _start_reader(self) -> None:
        def _read():
            for line in self.process.stdout:
                self._output_queue.put(line)

        t = threading.Thread(target=_read, daemon=True)
        t.start()

    def execute(self, command: str) -> str:
        self.process.stdin.write(command + f"\necho '{_SENTINEL}'\n")
        self.process.stdin.flush()

        lines: list[str] = []
        while True:
            try:
                line = self._output_queue.get(timeout=_TIMEOUT)
            except queue.Empty:
                lines.append("[bash_session: timed out waiting for output]")
                break
            if line.strip() == _SENTINEL:
                break
            lines.append(line)

        return "".join(lines).strip()

    def restart(self) -> None:
        self.process.terminate()
        self.__init__()


_session = BashSession()


@tool
def bash_execute(command: str) -> str:
    """Execute a bash command in a persistent shell session and return its output.

    Use this for any file system operations, searches, or shell tasks.
    The session persists between calls, so environment variables and working
    directory changes carry over.

    Args:
        command: The bash command to run.
    """
    return _session.execute(command)

if __name__ == "__main__":
    from langchain.chat_models import init_chat_model
    from langchain.agents import create_agent
    from dotenv import load_dotenv

    from utils import parse_langchain_history

    load_dotenv()

    DEFAULT_MODEL = "gemini-3.5-flash"
    model = init_chat_model(f"google_genai:{DEFAULT_MODEL}")

    tools = [bash_execute]
    agent = create_agent(model, tools=tools)

    prompt = "show me all the files in the project"
    prompt = r"Create a new directory called 'api' inside tools/ with three empty files"
    prompt = "Find all TODO comments in the project and show the file name and line number"

    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    parse_langchain_history(result['messages'])
