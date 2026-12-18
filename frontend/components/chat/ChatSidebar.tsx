// "use client";

// import {
//     Plus,
//     UserRound,
//     Code2,
//     BriefcaseBusiness,
//     FolderCode,
//     Mail,
//     PanelLeftClose,
// } from "lucide-react";

// interface ChatSidebarProps {
//     isOpen: boolean;
//     onClose: () => void;
//     onNewChat: () => void;
//     onSelectQuestion: (question: string) => void;
// }

// const topics = [
//     {
//         icon: UserRound,
//         label: "About Dayal",
//         question: "Who is Dayal Kumar Sarkar?",
//     },
//     {
//         icon: Code2,
//         label: "Technical skills",
//         question: "What are Dayal's technical skills?",
//     },
//     {
//         icon: BriefcaseBusiness,
//         label: "Work experience",
//         question: "Tell me about Dayal's work experience.",
//     },
//     {
//         icon: FolderCode,
//         label: "Projects",
//         question: "Tell me about Dayal's projects.",
//     },
//     {
//         icon: Mail,
//         label: "Contact information",
//         question: "How can I connect with Dayal?",
//     },
// ];

// export default function ChatSidebar({
//     isOpen,
//     onClose,
//     onNewChat,
//     onSelectQuestion,
// }: ChatSidebarProps) {
//     return (
//         <>
//             {/* Mobile overlay */}
//             {isOpen && (
//                 <div
//                     className="fixed inset-0 z-30 bg-black/60 md:hidden"
//                     onClick={onClose}
//                 />
//             )}

//             <aside
//                 className={`
//           fixed inset-y-0 left-0 z-40
//           flex w-64 shrink-0 flex-col
//           border-r border-neutral-800
//           bg-[#212121] p-4
//           transition-transform duration-300
//           md:relative
//           ${isOpen
//                         ? "translate-x-0"
//                         : "-translate-x-full md:hidden"
//                     }
//         `}
//             >
//                 {/* Sidebar heading */}
//                 <div className="mb-6 flex items-center justify-between">
//                     <h1 className="text-lg font-semibold">
//                         Ask DK
//                     </h1>

//                     <button
//                         onClick={onClose}
//                         aria-label="Close sidebar"
//                         className="rounded-lg p-2 text-neutral-400 hover:bg-neutral-700"
//                     >
//                         <PanelLeftClose size={19} />
//                     </button>
//                 </div>

//                 {/* New chat */}
//                 <button
//                     onClick={onNewChat}
//                     className="flex items-center gap-3 rounded-xl border
//           border-neutral-700 px-4 py-3 text-sm
//           transition hover:bg-neutral-700"
//                 >
//                     <Plus size={18} />
//                     New chat
//                 </button>

//                 {/* Professional topics */}
//                 <div className="mt-8">
//                     <p className="mb-3 px-3 text-xs font-medium
//           uppercase tracking-wider text-neutral-500">
//                         Explore
//                     </p>

//                     <nav className="space-y-1">
//                         {topics.map((topic) => {
//                             const Icon = topic.icon;

//                             return (
//                                 <button
//                                     key={topic.label}
//                                     onClick={() => {
//                                         onSelectQuestion(topic.question);

//                                         if (window.innerWidth < 768) {
//                                             onClose();
//                                         }
//                                     }}
//                                     className="flex w-full items-center gap-3
//                   rounded-lg px-3 py-3 text-left text-sm
//                   text-neutral-300 transition
//                   hover:bg-neutral-700"
//                                 >
//                                     <Icon size={18} />
//                                     {topic.label}
//                                 </button>
//                             );
//                         })}
//                     </nav>
//                 </div>

//                 {/* Profile section */}
//                 <div className="mt-auto border-t border-neutral-700 pt-4">
//                     <div className="flex items-center gap-3">
//                         <div className="flex h-10 w-10 items-center
//             justify-center rounded-full bg-neutral-700
//             text-sm font-semibold">
//                             DS
//                         </div>

//                         <div>
//                             <p className="text-sm font-medium">
//                                 Dayal Sarkar
//                             </p>

//                             <p className="text-xs text-neutral-400">
//                                 Software Developer
//                             </p>
//                         </div>
//                     </div>
//                 </div>
//             </aside>
//         </>
//     );
// }



"use client";

import { useState } from "react";

import {
    SquarePen,
    PanelLeftClose,
    MessageSquare,
    MoreHorizontal,
    Pencil,
    Trash2,
    Check,
    X,
    UserRound,
    Code2,
    BriefcaseBusiness,
    FolderCode,
    Mail,
} from "lucide-react";

import type {
    Conversation,
} from "@/types/chat";


interface ChatSidebarProps {
    isOpen: boolean;

    onClose: () => void;

    onNewChat: () => void;

    onSelectQuestion: (question: string) => void;

    conversations: Conversation[];

    activeConversationId: string | null;

    onSelectConversation: (id: string) => void;

    onRenameConversation: (
        id: string,
        title: string
    ) => void;

    onDeleteConversation: (id: string) => void;

    onClearHistory: () => void;
}


// Suggested professional topics
const topics = [
    {
        label: "About Dayal",
        icon: UserRound,
        question: "Who is Dayal Kumar Sarkar?",
    },
    {
        label: "Technical skills",
        icon: Code2,
        question: "What are Dayal's technical skills?",
    },
    {
        label: "Work experience",
        icon: BriefcaseBusiness,
        question: "Tell me about Dayal's work experience.",
    },
    {
        label: "Projects",
        icon: FolderCode,
        question: "What projects has Dayal worked on?",
    },
    {
        label: "Contact information",
        icon: Mail,
        question: "How can I contact Dayal?",
    },
];


// Group conversations by last updated date
function getConversationGroup(
    date: string
): string {

    const conversationDate = new Date(date);

    const today = new Date();

    const yesterday = new Date();

    yesterday.setDate(
        today.getDate() - 1
    );

    if (
        conversationDate.toDateString() ===
        today.toDateString()
    ) {
        return "Today";
    }

    if (
        conversationDate.toDateString() ===
        yesterday.toDateString()
    ) {
        return "Yesterday";
    }

    return "Previous conversations";
}


export default function ChatSidebar({
    isOpen,
    onClose,
    onNewChat,
    onSelectQuestion,
    conversations,
    activeConversationId,
    onSelectConversation,
    onRenameConversation,
    onDeleteConversation,
    onClearHistory,
}: ChatSidebarProps) {

    const [openMenuId, setOpenMenuId] =
        useState<string | null>(null);

    const [editingId, setEditingId] =
        useState<string | null>(null);

    const [editingTitle, setEditingTitle] =
        useState("");


    const groups = [
        "Today",
        "Yesterday",
        "Previous conversations",
    ];


    function closeOnMobile() {
        if (window.innerWidth < 768) {
            onClose();
        }
    }


    function startRename(
        conversation: Conversation
    ) {
        setEditingId(conversation.id);

        setEditingTitle(conversation.title);

        setOpenMenuId(null);
    }


    function saveRename() {

        if (
            editingId &&
            editingTitle.trim()
        ) {
            onRenameConversation(
                editingId,
                editingTitle
            );
        }

        setEditingId(null);

        setEditingTitle("");
    }


    function cancelRename() {
        setEditingId(null);

        setEditingTitle("");
    }


    function handleDelete(
        conversation: Conversation
    ) {

        const confirmed = window.confirm(
            `Delete "${conversation.title}"?`
        );

        if (confirmed) {
            onDeleteConversation(
                conversation.id
            );
        }

        setOpenMenuId(null);
    }


    function handleClearHistory() {

        const confirmed = window.confirm(
            "Delete all saved conversations? This cannot be undone."
        );

        if (confirmed) {
            onClearHistory();
        }
    }


    return (
        <>

            {/* Mobile overlay */}
            {isOpen && (
                <button
                    type="button"
                    aria-label="Close sidebar"
                    onClick={onClose}
                    className="fixed inset-0 z-40 bg-black/60 md:hidden"
                />
            )}

            <aside
                className={`
          fixed inset-y-0 left-0 z-50
          flex h-full w-64 shrink-0 flex-col
          border-r border-neutral-800
          bg-[#111111]
          transition-transform duration-200
          md:relative md:z-auto
          ${isOpen
                        ? "translate-x-0"
                        : "-translate-x-full md:hidden"
                    }
        `}
            >

                {/* Sidebar header */}
                <div className="flex items-center justify-between p-4">

                    <div className="flex items-center gap-3">

                        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-neutral-200 text-sm font-bold text-black">
                            DK
                        </div>

                        <div>
                            <h1 className="font-semibold text-neutral-100">
                                Ask DK
                            </h1>

                            <p className="text-xs text-neutral-500">
                                Beyond the resume.
                            </p>
                        </div>

                    </div>

                    <button
                        type="button"
                        onClick={onClose}
                        title="Close sidebar"
                        aria-label="Close sidebar"
                        className="rounded-lg p-2 text-neutral-400 hover:bg-neutral-800 hover:text-white"
                    >
                        <PanelLeftClose size={19} />
                    </button>

                </div>


                {/* New chat button */}
                <div className="px-3 pb-4">

                    <button
                        type="button"
                        onClick={() => {
                            onNewChat();
                            closeOnMobile();
                        }}
                        className="flex w-full items-center gap-3 rounded-xl border border-neutral-700 px-3 py-3 text-sm text-neutral-200 transition hover:bg-neutral-800"
                    >
                        <SquarePen size={18} />

                        New chat
                    </button>

                </div>


                {/* Scrollable sidebar content */}
                <div className="min-h-0 flex-1 overflow-y-auto px-3">


                    {/* Suggested topics */}
                    <div className="mb-6">

                        <p className="mb-2 px-2 text-xs font-medium text-neutral-500">
                            Explore Dayal
                        </p>

                        {topics.map((topic) => {

                            const Icon = topic.icon;

                            return (
                                <button
                                    type="button"
                                    key={topic.label}
                                    onClick={() => {
                                        onSelectQuestion(topic.question);
                                        closeOnMobile();
                                    }}
                                    className="flex w-full items-center gap-3 rounded-lg px-2 py-2.5 text-left text-sm text-neutral-300 hover:bg-neutral-800"
                                >
                                    <Icon
                                        size={16}
                                        className="shrink-0"
                                    />

                                    {topic.label}
                                </button>
                            );
                        })}

                    </div>


                    {/* Chat history heading */}
                    <div className="mb-3 flex items-center justify-between px-2">

                        <p className="text-xs font-medium text-neutral-500">
                            Your chats
                        </p>

                        {conversations.length > 0 && (
                            <button
                                type="button"
                                onClick={handleClearHistory}
                                title="Clear all chat history"
                                aria-label="Clear all chat history"
                                className="rounded p-1 text-neutral-500 hover:bg-neutral-800 hover:text-red-400"
                            >
                                <Trash2 size={14} />
                            </button>
                        )}

                    </div>


                    {/* Empty history */}
                    {conversations.length === 0 && (
                        <p className="px-2 py-3 text-xs leading-relaxed text-neutral-600">
                            Your conversations will appear here.
                        </p>
                    )}


                    {/* Grouped chat history */}
                    {groups.map((group) => {

                        const groupConversations =
                            conversations.filter(
                                (conversation) =>
                                    getConversationGroup(
                                        conversation.updatedAt
                                    ) === group
                            );

                        if (groupConversations.length === 0) {
                            return null;
                        }

                        return (
                            <section
                                key={group}
                                className="mb-5"
                            >

                                <p className="mb-2 px-2 text-xs text-neutral-500">
                                    {group}
                                </p>

                                {groupConversations.map(
                                    (conversation) => {

                                        const isActive =
                                            activeConversationId ===
                                            conversation.id;

                                        return (
                                            <div
                                                key={conversation.id}
                                                className={`
                          relative mb-1 flex items-center
                          rounded-lg
                          ${isActive
                                                        ? "bg-neutral-800"
                                                        : "hover:bg-neutral-900"
                                                    }
                        `}
                                            >

                                                {/* Rename mode */}
                                                {editingId === conversation.id ? (

                                                    <div className="flex w-full items-center gap-1 p-2">

                                                        <input
                                                            autoFocus
                                                            value={editingTitle}
                                                            maxLength={100}
                                                            aria-label="Conversation title"
                                                            onChange={(event) =>
                                                                setEditingTitle(
                                                                    event.target.value
                                                                )
                                                            }
                                                            onKeyDown={(event) => {
                                                                if (event.key === "Enter") {
                                                                    saveRename();
                                                                }

                                                                if (event.key === "Escape") {
                                                                    cancelRename();
                                                                }
                                                            }}
                                                            className="min-w-0 flex-1 rounded border border-neutral-600 bg-neutral-900 px-2 py-1 text-sm text-white outline-none"
                                                        />

                                                        <button
                                                            type="button"
                                                            onClick={saveRename}
                                                            aria-label="Save title"
                                                            className="p-1 text-green-400"
                                                        >
                                                            <Check size={16} />
                                                        </button>

                                                        <button
                                                            type="button"
                                                            onClick={cancelRename}
                                                            aria-label="Cancel rename"
                                                            className="p-1 text-neutral-400"
                                                        >
                                                            <X size={16} />
                                                        </button>

                                                    </div>

                                                ) : (

                                                    <>

                                                        {/* Select conversation */}
                                                        <button
                                                            type="button"
                                                            title={conversation.title}
                                                            onClick={() => {
                                                                onSelectConversation(
                                                                    conversation.id
                                                                );

                                                                setOpenMenuId(null);

                                                                closeOnMobile();
                                                            }}
                                                            className="flex min-w-0 flex-1 items-center gap-2 px-2 py-3 text-left"
                                                        >

                                                            <MessageSquare
                                                                size={15}
                                                                className="shrink-0 text-neutral-500"
                                                            />

                                                            <span className="truncate text-sm text-neutral-300">
                                                                {conversation.title}
                                                            </span>

                                                        </button>


                                                        {/* Conversation options */}
                                                        <button
                                                            type="button"
                                                            aria-label="Conversation options"
                                                            aria-expanded={
                                                                openMenuId === conversation.id
                                                            }
                                                            onClick={() =>
                                                                setOpenMenuId(
                                                                    openMenuId === conversation.id
                                                                        ? null
                                                                        : conversation.id
                                                                )
                                                            }
                                                            className="mr-1 rounded-md p-2 text-neutral-400 hover:bg-neutral-700 hover:text-white"
                                                        >
                                                            <MoreHorizontal size={16} />
                                                        </button>


                                                        {/* Options dropdown */}
                                                        {openMenuId === conversation.id && (

                                                            <div className="absolute right-1 top-full z-20 mt-1 w-36 rounded-xl border border-neutral-700 bg-neutral-900 p-1 shadow-xl">

                                                                <button
                                                                    type="button"
                                                                    onClick={() =>
                                                                        startRename(conversation)
                                                                    }
                                                                    className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-neutral-200 hover:bg-neutral-800"
                                                                >
                                                                    <Pencil size={14} />

                                                                    Rename
                                                                </button>

                                                                <button
                                                                    type="button"
                                                                    onClick={() =>
                                                                        handleDelete(conversation)
                                                                    }
                                                                    className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm text-red-400 hover:bg-neutral-800"
                                                                >
                                                                    <Trash2 size={14} />

                                                                    Delete
                                                                </button>

                                                            </div>
                                                        )}

                                                    </>
                                                )}

                                            </div>
                                        );
                                    }
                                )}

                            </section>
                        );
                    })}

                </div>


                {/* Sidebar footer */}
                <div className="border-t border-neutral-800 p-4">

                    <div className="flex items-center gap-3">

                        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-neutral-800 text-xs font-semibold text-neutral-200">
                            DK
                        </div>

                        <div className="min-w-0">

                            <p className="truncate text-sm font-medium text-neutral-200">
                                Dayal Sarkar
                            </p>

                            <p className="text-xs text-neutral-500">
                                Software Developer
                            </p>

                        </div>

                    </div>

                    <p className="mt-3 text-xs leading-relaxed text-neutral-600">
                        Chats are saved locally in your browser.
                    </p>

                </div>

            </aside>

        </>
    );
}
