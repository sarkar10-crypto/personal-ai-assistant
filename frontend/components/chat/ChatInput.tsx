"use client";

import { useEffect, useRef, useState } from "react";
import { ArrowUp, Square } from "lucide-react";

interface ChatInputProps {
    onSend: (question: string) => void;
    onStop: () => void;
    isLoading: boolean;
}

export default function ChatInput({
    onSend,
    onStop,
    isLoading,
}: ChatInputProps) {
    const [question, setQuestion] = useState("");

    const textareaRef = useRef<HTMLTextAreaElement>(null);

    // Automatically resize the textarea
    useEffect(() => {
        const textarea = textareaRef.current;

        if (textarea) {
            textarea.style.height = "auto";

            textarea.style.height =
                `${Math.min(textarea.scrollHeight, 160)}px`;
        }
    }, [question]);

    const handleSubmit = () => {
        const trimmedQuestion = question.trim();

        if (!trimmedQuestion || isLoading) {
            return;
        }

        onSend(trimmedQuestion);
        setQuestion("");
    };

    return (
        <div className="mx-auto w-full max-w-3xl px-4 pb-4">

            <form
                onSubmit={(event) => {
                    event.preventDefault();
                    handleSubmit();
                }}
                className="rounded-3xl border border-neutral-700
        bg-[#2b2b2b] p-3 shadow-lg"
            >
                <textarea
                    ref={textareaRef}
                    value={question}
                    maxLength={2000}
                    rows={1}
                    aria-label="Ask a question about Dayal"
                    placeholder="Ask anything about Dayal..."
                    onChange={(event) => {
                        setQuestion(event.target.value);
                    }}
                    onKeyDown={(event) => {
                        // Enter sends the message.
                        // Shift + Enter creates a new line.
                        if (
                            event.key === "Enter" &&
                            !event.shiftKey &&
                            !event.nativeEvent.isComposing
                        ) {
                            event.preventDefault();
                            handleSubmit();
                        }
                    }}
                    className="max-h-40 w-full resize-none
          bg-transparent px-2 py-2 text-sm
          leading-relaxed outline-none
          placeholder:text-neutral-500 md:text-base"
                />

                <div className="flex items-center justify-between px-1">
                    <span className="text-xs text-neutral-500">
                        Professional questions only
                    </span>

                    {isLoading ? (
                        <button
                            type="button"
                            onClick={onStop}
                            aria-label="Stop waiting for response"
                            className="flex h-9 w-9 items-center
              justify-center rounded-full bg-white
              text-black hover:bg-neutral-300"
                        >
                            <Square size={15} fill="currentColor" />
                        </button>
                    ) : (
                        <button
                            type="submit"
                            disabled={!question.trim()}
                            aria-label="Send message"
                            className="flex h-9 w-9 items-center
              justify-center rounded-full bg-white
              text-black transition hover:bg-neutral-300
              disabled:cursor-not-allowed
              disabled:bg-neutral-600
              disabled:text-neutral-400"
                        >
                            <ArrowUp size={22} />
                        </button>
                    )}
                </div>
            </form>

            <p className="mt-3 text-center text-[11px]
      text-neutral-500">
                AI-generated responses may contain inaccuracies.
                Verify important professional information.
            </p>
        </div>
    );
}