// "use client";

// import { useState } from "react";
// import { Bot, Copy, Check } from "lucide-react";
// import ReactMarkdown from "react-markdown";
// import remarkGfm from "remark-gfm";

// import type { Message } from "@/types/chat";

// interface ChatMessageProps {
//     message: Message;
// }

// export default function ChatMessage({
//     message,
// }: ChatMessageProps) {
//     const [copied, setCopied] = useState(false);

//     const isUser = message.role === "user";

//     // Copy assistant response
//     const handleCopy = async () => {
//         try {
//             await navigator.clipboard.writeText(message.content);

//             setCopied(true);

//             setTimeout(() => {
//                 setCopied(false);
//             }, 2000);
//         } catch {
//             setCopied(false);
//         }
//     };

//     // User message
//     if (isUser) {
//         return (
//             <div className="flex justify-end">
//                 <div className="max-w-[85%] whitespace-pre-wrap
//         break-words rounded-3xl bg-neutral-800
//         px-5 py-3 text-sm leading-relaxed md:text-base">
//                     {message.content}
//                 </div>
//             </div>
//         );
//     }

//     // Assistant message
//     return (
//         <div className="flex items-start gap-3">

//             {/* Assistant avatar */}
//             <div className="flex h-9 w-9 shrink-0 items-center
//       justify-center rounded-full border
//       border-neutral-700 bg-neutral-800">
//                 <Bot size={20} />
//             </div>

//             <div className="min-w-0 flex-1">

//                 <p className="mb-2 text-sm font-semibold">
//                     Ask DK
//                 </p>

//                 {/* Markdown response */}
//                 <div className="break-words text-sm leading-7 md:text-base">
//                     <ReactMarkdown
//                         remarkPlugins={[remarkGfm]}
//                         components={{
//                             h1: ({ children }) => (
//                                 <h1 className="mb-4 mt-5 text-2xl font-bold">
//                                     {children}
//                                 </h1>
//                             ),

//                             h2: ({ children }) => (
//                                 <h2 className="mb-3 mt-5 text-xl font-semibold">
//                                     {children}
//                                 </h2>
//                             ),

//                             h3: ({ children }) => (
//                                 <h3 className="mb-2 mt-4 text-lg font-semibold">
//                                     {children}
//                                 </h3>
//                             ),

//                             p: ({ children }) => (
//                                 <p className="mb-3">{children}</p>
//                             ),

//                             ul: ({ children }) => (
//                                 <ul className="mb-4 list-disc space-y-1 pl-6">
//                                     {children}
//                                 </ul>
//                             ),

//                             ol: ({ children }) => (
//                                 <ol className="mb-4 list-decimal space-y-1 pl-6">
//                                     {children}
//                                 </ol>
//                             ),

//                             strong: ({ children }) => (
//                                 <strong className="font-semibold text-white">
//                                     {children}
//                                 </strong>
//                             ),

//                             a: ({ href, children }) => (
//                                 <a
//                                     href={href}
//                                     target="_blank"
//                                     rel="noopener noreferrer"
//                                     className="break-all text-blue-400
//                   underline underline-offset-4
//                   hover:text-blue-300"
//                                 >
//                                     {children}
//                                 </a>
//                             ),

//                             blockquote: ({ children }) => (
//                                 <blockquote className="my-3 border-l-2
//                 border-neutral-600 pl-4 text-neutral-400">
//                                     {children}
//                                 </blockquote>
//                             ),

//                             pre: ({ children }) => (
//                                 <pre className="my-4 overflow-x-auto
//                 rounded-xl border border-neutral-800
//                 bg-black p-4 text-sm">
//                                     {children}
//                                 </pre>
//                             ),

//                             code: ({ children }) => (
//                                 <code className="rounded bg-neutral-800
//                 px-1 py-0.5 font-mono text-sm">
//                                     {children}
//                                 </code>
//                             ),

//                             table: ({ children }) => (
//                                 <div className="my-4 overflow-x-auto">
//                                     <table className="w-full border-collapse text-sm">
//                                         {children}
//                                     </table>
//                                 </div>
//                             ),

//                             th: ({ children }) => (
//                                 <th className="border border-neutral-700
//                 bg-neutral-800 p-3 text-left font-semibold">
//                                     {children}
//                                 </th>
//                             ),

//                             td: ({ children }) => (
//                                 <td className="border border-neutral-700 p-3">
//                                     {children}
//                                 </td>
//                             ),
//                         }}
//                     >
//                         {message.content}
//                     </ReactMarkdown>
//                 </div>

//                 {/* Message actions */}
//                 <button
//                     onClick={handleCopy}
//                     aria-label="Copy response"
//                     title={copied ? "Copied" : "Copy response"}
//                     className="mt-2 rounded-lg p-2 text-neutral-500
//           transition hover:bg-neutral-800 hover:text-white"
//                 >
//                     {copied ? (
//                         <Check size={16} className="text-green-400" />
//                     ) : (
//                         <Copy size={16} />
//                     )}
//                 </button>
//             </div>
//         </div>
//     );
// }






"use client";

import {
    useEffect,
    useRef,
    useState,
} from "react";

import {
    Bot,
    Copy,
    Check,
    CircleStop,
    AlertCircle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";

import remarkGfm from "remark-gfm";

import type {
    Message,
} from "@/types/chat";


interface ChatMessageProps {
    message: Message;

    // NEW: Whether this message is being generated
    isStreaming?: boolean;
}


export default function ChatMessage({
    message,
    isStreaming = false,
}: ChatMessageProps) {

    const [copied, setCopied] =
        useState(false);

    const copyTimeoutRef =
        useRef<ReturnType<typeof setTimeout> | null>(
            null
        );


    useEffect(() => {

        return () => {

            if (copyTimeoutRef.current) {

                clearTimeout(
                    copyTimeoutRef.current
                );
            }
        };

    }, []);


    // ----------------------------------------
    // Copy assistant response
    // ----------------------------------------

    async function handleCopy() {

        try {

            await navigator.clipboard.writeText(
                message.content
            );

            setCopied(true);

            if (copyTimeoutRef.current) {

                clearTimeout(
                    copyTimeoutRef.current
                );
            }

            copyTimeoutRef.current = setTimeout(
                () => setCopied(false),
                2000
            );

        } catch {

            setCopied(false);
        }
    }


    // ----------------------------------------
    // USER MESSAGE
    // ----------------------------------------

    if (message.role === "user") {

        return (

            <div className="flex justify-end">

                <div className="max-w-[85%] whitespace-pre-wrap break-words rounded-3xl bg-[#303030] px-5 py-3 text-sm leading-7 text-neutral-100 sm:text-base">

                    {message.content}

                </div>

            </div>
        );
    }


    // ----------------------------------------
    // ASSISTANT MESSAGE
    // ----------------------------------------

    return (

        <div className="flex items-start gap-3 sm:gap-4">


            {/* Assistant avatar */}
            <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-neutral-700 bg-neutral-900">

                <Bot
                    size={18}
                    className="text-neutral-200"
                />

            </div>


            <div className="min-w-0 flex-1">


                {/* Assistant name */}
                <div className="mb-2 flex items-center gap-2">

                    <span className="text-sm font-semibold text-neutral-100">
                        Ask DK
                    </span>

                </div>


                {/* Markdown response */}
                <div className="break-words text-sm leading-7 text-neutral-200 sm:text-base">

                    <ReactMarkdown

                        remarkPlugins={[remarkGfm]}

                        components={{

                            h1: ({ children }) => (

                                <h1 className="mb-4 mt-6 text-2xl font-semibold text-white">

                                    {children}

                                </h1>
                            ),


                            h2: ({ children }) => (

                                <h2 className="mb-3 mt-6 text-xl font-semibold text-white">

                                    {children}

                                </h2>
                            ),


                            h3: ({ children }) => (

                                <h3 className="mb-2 mt-5 text-lg font-semibold text-white">

                                    {children}

                                </h3>
                            ),


                            p: ({ children }) => (

                                <p className="mb-3 last:mb-0">

                                    {children}

                                </p>
                            ),


                            ul: ({ children }) => (

                                <ul className="mb-4 list-disc space-y-2 pl-6">

                                    {children}

                                </ul>
                            ),


                            ol: ({ children }) => (

                                <ol className="mb-4 list-decimal space-y-2 pl-6">

                                    {children}

                                </ol>
                            ),


                            li: ({ children }) => (

                                <li className="pl-1">

                                    {children}

                                </li>
                            ),


                            strong: ({ children }) => (

                                <strong className="font-semibold text-white">

                                    {children}

                                </strong>
                            ),


                            a: ({ href, children }) => (

                                <a
                                    href={href}
                                    target="_blank"
                                    rel="noopener noreferrer"
                                    className="break-all text-blue-400 underline underline-offset-4 hover:text-blue-300"
                                >

                                    {children}

                                </a>
                            ),


                            blockquote: ({ children }) => (

                                <blockquote className="my-4 border-l-2 border-neutral-600 pl-4 text-neutral-400">

                                    {children}

                                </blockquote>
                            ),


                            pre: ({ children }) => (

                                <pre className="my-4 overflow-x-auto rounded-xl border border-neutral-800 bg-[#101010] p-4 text-sm">

                                    {children}

                                </pre>
                            ),


                            code: ({ children, className }) => (

                                <code
                                    className={
                                        className ??
                                        "rounded bg-neutral-800 px-1.5 py-0.5 font-mono text-sm"
                                    }
                                >

                                    {children}

                                </code>
                            ),


                            table: ({ children }) => (

                                <div className="my-4 overflow-x-auto">

                                    <table className="w-full border-collapse text-left text-sm">

                                        {children}

                                    </table>

                                </div>
                            ),


                            th: ({ children }) => (

                                <th className="border border-neutral-700 bg-neutral-800 px-3 py-2 font-semibold">

                                    {children}

                                </th>
                            ),


                            td: ({ children }) => (

                                <td className="border border-neutral-700 px-3 py-2">

                                    {children}

                                </td>
                            ),


                            hr: () => (

                                <hr className="my-5 border-neutral-700" />
                            ),

                        }}

                    >

                        {message.content}

                    </ReactMarkdown>

                </div>


                {/* NEW: Streaming cursor */}
                {isStreaming && (

                    <span
                        aria-label="Generating response"
                        className="mt-1 inline-block h-4 w-2 animate-pulse rounded-sm bg-neutral-200 align-middle"
                    />

                )}


                {/* NEW: Interrupted response status */}
                {!isStreaming &&
                    message.status === "stopped" && (

                        <div className="mt-3 flex items-center gap-2 text-xs text-neutral-500">

                            <CircleStop size={14} />

                            Generation stopped

                        </div>

                    )}


                {/* NEW: Failed response status */}
                {!isStreaming &&
                    message.status === "error" && (

                        <div className="mt-3 flex items-center gap-2 text-xs text-amber-400">

                            <AlertCircle size={14} />

                            Response interrupted

                        </div>

                    )}


                {/* Copy button appears after generation */}
                {!isStreaming &&
                    message.content.trim() && (

                        <div className="mt-3 flex items-center gap-2">

                            <button

                                type="button"

                                onClick={handleCopy}

                                title={
                                    copied
                                        ? "Copied"
                                        : "Copy response"
                                }

                                aria-label={
                                    copied
                                        ? "Copied"
                                        : "Copy response"
                                }

                                className="rounded-lg p-2 text-neutral-500 transition hover:bg-neutral-800 hover:text-neutral-200"

                            >

                                {copied ? (

                                    <Check
                                        size={16}
                                        className="text-green-400"
                                    />

                                ) : (

                                    <Copy size={16} />

                                )}

                            </button>

                        </div>

                    )}

            </div>

        </div>
    );
}
