"use client";

import { PanelLeftOpen, Bot } from "lucide-react";

interface ChatHeaderProps {
    onToggleSidebar: () => void;
    isSidebarOpen: boolean;
    isOnline: boolean;
}

export default function ChatHeader({
    onToggleSidebar,
    isSidebarOpen,
    isOnline,
}: ChatHeaderProps) {
    return (
        <header className="flex h-16 shrink-0 items-center
    justify-between border-b border-neutral-800 px-4 md:px-6">
            <div className="flex items-center gap-3">

                {!isSidebarOpen && (
                    <button
                        onClick={onToggleSidebar}
                        aria-label="Open sidebar"
                        className="rounded-lg p-2 text-neutral-400
            hover:bg-neutral-800"
                    >
                        <PanelLeftOpen size={21} />
                    </button>
                )}

                <Bot size={22} className="text-neutral-300" />

                <h2 className="text-sm font-semibold md:text-base">
                    Ask DK
                </h2>
            </div>

            {/* Backend availability indicator */}
            <div className="flex items-center gap-2">
                <span
                    className={`h-2 w-2 rounded-full ${isOnline
                            ? "bg-green-500"
                            : "bg-neutral-500"
                        }`}
                />

                <span className="text-xs text-neutral-400">
                    {isOnline ? "Online" : "Unavailable"}
                </span>
            </div>
        </header>
    );
}