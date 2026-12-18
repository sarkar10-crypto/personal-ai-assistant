"use client";

import {
    Code2,
    FolderCode,
    BriefcaseBusiness,
    Mail,
    ArrowUpRight,
} from "lucide-react";

interface WelcomeScreenProps {
    onSelectQuestion: (question: string) => void;
}

const suggestions = [
    {
        icon: Code2,
        title: "Technical skills",
        description: "Explore his technologies and expertise",
        question: "What are Dayal's technical skills?",
    },
    {
        icon: FolderCode,
        title: "Explore projects",
        description: "Discover the applications he has built",
        question: "Tell me about Dayal's projects.",
    },
    {
        icon: BriefcaseBusiness,
        title: "Work experience",
        description: "Learn about his professional journey",
        question: "Tell me about Dayal's work experience.",
    },
    {
        icon: Mail,
        title: "Hiring and contact",
        description: "Connect for professional opportunities",
        question: "How can I connect with Dayal?",
    },
];

export default function WelcomeScreen({
    onSelectQuestion,
}: WelcomeScreenProps) {
    return (
        <div className="mx-auto flex w-full max-w-3xl
    flex-1 flex-col items-center justify-center px-4 py-10">

            {/* Personal logo placeholder */}
            <div className="mb-6 flex h-20 w-20 items-center
      justify-center rounded-3xl border border-neutral-700
      bg-neutral-800 text-3xl font-bold">
                DS
            </div>

            <h1 className="text-center text-3xl font-semibold
      tracking-tight md:text-4xl">
                Get to know Dayal.
            </h1>

            <p className="mt-3 max-w-lg text-center text-sm
      leading-relaxed text-neutral-400 md:text-base">
                Explore his professional journey, technical skills,
                projects and career opportunities through his
                personal AI assistant.
            </p>

            {/* Suggested questions */}
            <div className="mt-10 grid w-full grid-cols-1
      gap-3 sm:grid-cols-2">
                {suggestions.map((item) => {
                    const Icon = item.icon;

                    return (
                        <button
                            key={item.title}
                            onClick={() => onSelectQuestion(item.question)}
                            className="group rounded-2xl border
              border-neutral-800 bg-neutral-900/40
              p-4 text-left transition
              hover:border-neutral-600 hover:bg-neutral-800"
                        >
                            <div className="mb-3 flex items-center justify-between">
                                <Icon
                                    size={22}
                                    className="text-neutral-300"
                                />

                                <ArrowUpRight
                                    size={17}
                                    className="text-neutral-600 transition
                  group-hover:text-white"
                                />
                            </div>

                            <h3 className="text-sm font-medium">
                                {item.title}
                            </h3>

                            <p className="mt-1 text-xs leading-relaxed
              text-neutral-400">
                                {item.description}
                            </p>
                        </button>
                    );
                })}
            </div>
        </div>
    );
}