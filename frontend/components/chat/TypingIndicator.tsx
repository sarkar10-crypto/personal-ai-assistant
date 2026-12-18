import { Bot } from "lucide-react";

export default function TypingIndicator() {
    return (
        <div
            role="status"
            className="flex items-start gap-3"
        >
            <div className="flex h-9 w-9 items-center
      justify-center rounded-full border
      border-neutral-700 bg-neutral-800">
                <Bot size={20} />
            </div>

            <div>
                <p className="mb-3 text-sm font-semibold">
                    Ask DK
                </p>

                <div className="flex items-center gap-2">
                    <span className="h-2 w-2 animate-bounce
          rounded-full bg-neutral-400 [animation-delay:0ms]" />

                    <span className="h-2 w-2 animate-bounce
          rounded-full bg-neutral-400 [animation-delay:150ms]" />

                    <span className="h-2 w-2 animate-bounce
          rounded-full bg-neutral-400 [animation-delay:300ms]" />

                    <span className="ml-2 text-xs text-neutral-500">
                        Thinking...
                    </span>
                </div>
            </div>
        </div>
    );
}