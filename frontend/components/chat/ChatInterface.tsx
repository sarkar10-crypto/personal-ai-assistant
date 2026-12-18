



// "use client";

// import {
//     useEffect,
//     useRef,
//     useState,
// } from "react";

// import {
//     AlertCircle,
//     X,
//     LoaderCircle,
// } from "lucide-react";

// import ChatSidebar from "./ChatSidebar";

// import ChatHeader from "./ChatHeader";

// import ChatMessage from "./ChatMessage";

// import ChatInput from "./ChatInput";

// import WelcomeScreen from "./WelcomeScreen";

// import TypingIndicator from "./TypingIndicator";

// import {
//     sendMessage,
//     checkHealth,
// } from "@/lib/api";

// import {
//     useChatHistory,
// } from "@/hooks/useChatHistory";

// import type {
//     Message,
//     ChatHistoryMessage,
// } from "@/types/chat";


// // Tracks the currently running API request
// interface ActiveRequest {
//     conversationId: string;
//     controller: AbortController;
// }


// export default function ChatInterface() {

//     // ----------------------------------------
//     // Conversation history hook
//     // ----------------------------------------

//     const {
//         conversations,

//         activeConversation,

//         activeConversationId,

//         isHydrated,

//         storageError,

//         createConversation,

//         appendMessage,

//         startNewChat,

//         selectConversation,

//         renameConversation,

//         deleteConversation,

//         clearHistory,

//     } = useChatHistory();


//     // ----------------------------------------
//     // UI state
//     // ----------------------------------------

//     const [isSidebarOpen, setIsSidebarOpen] =
//         useState(false);

//     const [isOnline, setIsOnline] =
//         useState(false);

//     const [loadingConversationId, setLoadingConversationId] =
//         useState<string | null>(null);

//     const [error, setError] =
//         useState<string | null>(null);


//     // ----------------------------------------
//     // References
//     // ----------------------------------------

//     const messagesEndRef =
//         useRef<HTMLDivElement>(null);

//     const activeRequestRef =
//         useRef<ActiveRequest | null>(null);


//     // ----------------------------------------
//     // Derived state
//     // ----------------------------------------

//     const messages =
//         activeConversation?.messages ?? [];

//     const isLoading =
//         loadingConversationId !== null &&
//         loadingConversationId === activeConversationId;


//     // ----------------------------------------
//     // Open sidebar on desktop
//     // ----------------------------------------

//     useEffect(() => {

//         setIsSidebarOpen(
//             window.innerWidth >= 768
//         );

//     }, []);


//     // ----------------------------------------
//     // Check backend availability
//     // ----------------------------------------

//     useEffect(() => {

//         let active = true;

//         let healthController:
//             AbortController | null = null;

//         async function verifyBackend() {

//             healthController?.abort();

//             const controller = new AbortController();

//             healthController = controller;

//             try {

//                 const response = await checkHealth(
//                     controller.signal
//                 );

//                 if (
//                     active &&
//                     !controller.signal.aborted
//                 ) {
//                     setIsOnline(
//                         response.status === "healthy"
//                     );
//                 }

//             } catch {

//                 if (
//                     active &&
//                     !controller.signal.aborted
//                 ) {
//                     setIsOnline(false);
//                 }
//             }
//         }

//         void verifyBackend();

//         const interval = setInterval(
//             verifyBackend,
//             30000
//         );

//         return () => {
//             active = false;

//             clearInterval(interval);

//             healthController?.abort();
//         };

//     }, []);


//     // ----------------------------------------
//     // Scroll to the latest message
//     // ----------------------------------------

//     useEffect(() => {

//         messagesEndRef.current?.scrollIntoView({
//             behavior: "smooth",
//         });

//     }, [
//         messages.length,
//         activeConversationId,
//         isLoading,
//     ]);


//     // ----------------------------------------
//     // Cancel active request on unmount
//     // ----------------------------------------

//     useEffect(() => {

//         return () => {

//             activeRequestRef.current
//                 ?.controller.abort();

//             activeRequestRef.current = null;
//         };

//     }, []);


//     // ----------------------------------------
//     // Stop response generation on frontend
//     // ----------------------------------------

//     function handleStop() {

//         const activeRequest =
//             activeRequestRef.current;

//         if (activeRequest) {

//             activeRequest.controller.abort();

//             activeRequestRef.current = null;
//         }

//         setLoadingConversationId(null);
//     }


//     // ----------------------------------------
//     // Send a new message
//     // ----------------------------------------

//     async function handleSendMessage(
//         question: string
//     ) {

//         const trimmedQuestion = question.trim();

//         if (
//             !isHydrated ||
//             !trimmedQuestion ||
//             trimmedQuestion.length > 2000 ||
//             activeRequestRef.current
//         ) {
//             return;
//         }

//         setError(null);


//         // STEP 1:
//         // Capture previous conversation messages
//         // BEFORE adding the latest user question.

//         const history: ChatHistoryMessage[] =
//             messages.map((message) => ({
//                 role: message.role,
//                 content: message.content,
//             }));


//         // STEP 2:
//         // Create the latest user message.

//         const userMessage: Message = {
//             id: crypto.randomUUID(),

//             role: "user",

//             content: trimmedQuestion,

//             createdAt: new Date().toISOString(),
//         };


//         // STEP 3:
//         // Create a new conversation or append
//         // to the currently active conversation.

//         let conversationId: string;

//         if (activeConversationId) {

//             conversationId = activeConversationId;

//             appendMessage(
//                 conversationId,
//                 userMessage
//             );

//         } else {

//             conversationId = createConversation(
//                 userMessage
//             );
//         }


//         // STEP 4:
//         // Create an AbortController.

//         const controller = new AbortController();

//         const request: ActiveRequest = {
//             conversationId,
//             controller,
//         };

//         activeRequestRef.current = request;

//         setLoadingConversationId(
//             conversationId
//         );


//         try {

//             // STEP 5:
//             // Send latest question and previous history
//             // to the FastAPI backend.

//             const response = await sendMessage(
//                 trimmedQuestion,
//                 history,
//                 controller.signal
//             );


//             // Ignore stale or cancelled requests.
//             if (
//                 controller.signal.aborted ||
//                 activeRequestRef.current !== request
//             ) {
//                 return;
//             }


//             // STEP 6:
//             // Create the assistant message.

//             const assistantMessage: Message = {
//                 id: crypto.randomUUID(),

//                 role: "assistant",

//                 content: response.answer,

//                 createdAt: new Date().toISOString(),
//             };


//             // STEP 7:
//             // Save response to the conversation
//             // that originally initiated the request.

//             appendMessage(
//                 conversationId,
//                 assistantMessage
//             );

//             setIsOnline(true);

//         } catch (err) {

//             if (
//                 controller.signal.aborted ||
//                 activeRequestRef.current !== request
//             ) {
//                 return;
//             }

//             setError(
//                 err instanceof Error
//                     ? err.message
//                     : "Something went wrong. Please try again."
//             );

//         } finally {

//             // An older request must not reset
//             // the state of a newer request.

//             if (
//                 activeRequestRef.current === request
//             ) {

//                 activeRequestRef.current = null;

//                 setLoadingConversationId(null);
//             }
//         }
//     }


//     // ----------------------------------------
//     // Start a new chat
//     // ----------------------------------------

//     function handleNewChat() {

//         handleStop();

//         setError(null);

//         startNewChat();

//         if (window.innerWidth < 768) {
//             setIsSidebarOpen(false);
//         }
//     }


//     // ----------------------------------------
//     // Switch conversations
//     // ----------------------------------------

//     function handleSelectConversation(
//         conversationId: string
//     ) {

//         if (
//             conversationId === activeConversationId
//         ) {
//             return;
//         }

//         // Cancel the previous active request
//         // before changing conversations.

//         handleStop();

//         setError(null);

//         selectConversation(
//             conversationId
//         );
//     }


//     // ----------------------------------------
//     // Delete a conversation
//     // ----------------------------------------

//     function handleDeleteConversation(
//         conversationId: string
//     ) {

//         if (
//             activeRequestRef.current
//                 ?.conversationId === conversationId
//         ) {
//             handleStop();
//         }

//         if (
//             activeConversationId === conversationId
//         ) {
//             setError(null);
//         }

//         deleteConversation(
//             conversationId
//         );
//     }


//     // ----------------------------------------
//     // Clear all history
//     // ----------------------------------------

//     function handleClearHistory() {

//         handleStop();

//         setError(null);

//         clearHistory();
//     }


//     // ----------------------------------------
//     // Wait for LocalStorage initialization
//     // ----------------------------------------

//     if (!isHydrated) {

//         return (
//             <div className="flex h-dvh items-center justify-center bg-[#171717] text-neutral-400">

//                 <div className="flex items-center gap-3">

//                     <LoaderCircle
//                         size={20}
//                         className="animate-spin"
//                     />

//                     <span className="text-sm">
//                         Loading Ask DK...
//                     </span>

//                 </div>

//             </div>
//         );
//     }


//     // ----------------------------------------
//     // Main UI
//     // ----------------------------------------

//     return (

//         <div className="flex h-dvh overflow-hidden bg-[#171717] text-neutral-100">


//             {/* Conversation sidebar */}
//             <ChatSidebar

//                 isOpen={isSidebarOpen}

//                 onClose={() =>
//                     setIsSidebarOpen(false)
//                 }

//                 onNewChat={handleNewChat}

//                 onSelectQuestion={handleSendMessage}

//                 conversations={conversations}

//                 activeConversationId={
//                     activeConversationId
//                 }

//                 onSelectConversation={
//                     handleSelectConversation
//                 }

//                 onRenameConversation={
//                     renameConversation
//                 }

//                 onDeleteConversation={
//                     handleDeleteConversation
//                 }

//                 onClearHistory={
//                     handleClearHistory
//                 }

//             />


//             {/* Main conversation area */}
//             <main className="flex min-w-0 flex-1 flex-col">


//                 {/* Existing header */}
//                 <ChatHeader

//                     onToggleSidebar={() =>
//                         setIsSidebarOpen(
//                             (previous) => !previous
//                         )
//                     }

//                     isSidebarOpen={isSidebarOpen}

//                     isOnline={isOnline}

//                 />


//                 {/* LocalStorage error */}
//                 {storageError && (

//                     <div
//                         role="alert"
//                         className="border-b border-amber-900/50 bg-amber-950/30 px-4 py-2 text-center text-xs text-amber-300"
//                     >
//                         {storageError}
//                     </div>

//                 )}


//                 {/* Scrollable messages */}
//                 <div className="flex min-h-0 flex-1 flex-col overflow-y-auto">


//                     {/* Welcome screen */}
//                     {messages.length === 0 ? (

//                         <div className="flex flex-1 items-center justify-center">

//                             <WelcomeScreen
//                                 onSelectQuestion={
//                                     handleSendMessage
//                                 }
//                             />

//                         </div>

//                     ) : (

//                         <div className="mx-auto w-full max-w-3xl space-y-8 px-4 py-8 sm:px-6">

//                             {messages.map((message) => (

//                                 <ChatMessage
//                                     key={message.id}
//                                     message={message}
//                                 />

//                             ))}


//                             {/* Loading indicator */}
//                             {isLoading && (
//                                 <TypingIndicator />
//                             )}


//                             {/* API error message */}
//                             {error && (

//                                 <div
//                                     role="alert"
//                                     className="flex items-start gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-4 text-sm text-red-300"
//                                 >

//                                     <AlertCircle
//                                         size={18}
//                                         className="mt-0.5 shrink-0"
//                                     />

//                                     <p className="flex-1">
//                                         {error}
//                                     </p>

//                                     <button
//                                         type="button"
//                                         onClick={() =>
//                                             setError(null)
//                                         }
//                                         aria-label="Dismiss error"
//                                         className="text-red-400 hover:text-red-200"
//                                     >
//                                         <X size={16} />
//                                     </button>

//                                 </div>

//                             )}


//                             {/* Automatic scroll target */}
//                             <div ref={messagesEndRef} />

//                         </div>

//                     )}

//                 </div>


//                 {/* Existing chat input */}
//                 <ChatInput

//                     key={
//                         activeConversationId ??
//                         "new-chat"
//                     }

//                     onSend={handleSendMessage}

//                     onStop={handleStop}

//                     isLoading={isLoading}

//                 />

//             </main>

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
    AlertCircle,
    X,
    LoaderCircle,
} from "lucide-react";

import ChatSidebar from "./ChatSidebar";

import ChatHeader from "./ChatHeader";

import ChatMessage from "./ChatMessage";

import ChatInput from "./ChatInput";

import WelcomeScreen from "./WelcomeScreen";

import TypingIndicator from "./TypingIndicator";

import {
    streamMessage,
    checkHealth,
} from "@/lib/api";

import {
    useChatHistory,
} from "@/hooks/useChatHistory";

import type {
    Message,
    MessageStatus,
    ChatHistoryMessage,
} from "@/types/chat";


// ------------------------------------------
// NEW: ACTIVE STREAM STRUCTURE
// ------------------------------------------

interface ActiveRequest {

    conversationId: string;

    controller: AbortController;

    assistantMessage: Message;
}


// NEW: Temporary streaming message
interface StreamingState {

    conversationId: string;

    message: Message;
}


export default function ChatInterface() {


    // ----------------------------------------
    // PERSISTENT CONVERSATION HISTORY
    // ----------------------------------------

    const {
        conversations,

        activeConversation,

        activeConversationId,

        isHydrated,

        storageError,

        createConversation,

        appendMessage,

        startNewChat,

        selectConversation,

        renameConversation,

        deleteConversation,

        clearHistory,

    } = useChatHistory();


    // ----------------------------------------
    // UI STATE
    // ----------------------------------------

    const [isSidebarOpen, setIsSidebarOpen] =
        useState(false);

    const [isOnline, setIsOnline] =
        useState(false);

    const [error, setError] =
        useState<string | null>(null);


    // NEW: Temporary streaming state
    const [streamingState, setStreamingState] =
        useState<StreamingState | null>(null);


    // ----------------------------------------
    // REFERENCES
    // ----------------------------------------

    const messagesEndRef =
        useRef<HTMLDivElement>(null);

    const activeRequestRef =
        useRef<ActiveRequest | null>(null);

    const scrollContainerRef =
        useRef<HTMLDivElement>(null);

    const shouldAutoScrollRef =
        useRef(true);


    // ----------------------------------------
    // DERIVED STATE
    // ----------------------------------------

    const messages =
        activeConversation?.messages ?? [];


    const activeStreamingMessage =
        streamingState?.conversationId ===
            activeConversationId
            ? streamingState.message
            : null;


    const isLoading =
        activeStreamingMessage !== null;


    // ----------------------------------------
    // OPEN SIDEBAR ON DESKTOP
    // ----------------------------------------

    useEffect(() => {

        setIsSidebarOpen(
            window.innerWidth >= 768
        );

    }, []);


    // ----------------------------------------
    // BACKEND HEALTH CHECK
    // ----------------------------------------

    useEffect(() => {

        let active = true;

        let healthController:
            AbortController | null = null;


        async function verifyBackend() {

            healthController?.abort();

            const controller =
                new AbortController();

            healthController = controller;

            try {

                const response = await checkHealth(
                    controller.signal
                );

                if (
                    active &&
                    !controller.signal.aborted
                ) {

                    setIsOnline(
                        response.status === "healthy"
                    );
                }

            } catch {

                if (
                    active &&
                    !controller.signal.aborted
                ) {

                    setIsOnline(false);
                }
            }
        }


        void verifyBackend();

        const interval = setInterval(
            verifyBackend,
            30000
        );


        return () => {

            active = false;

            clearInterval(interval);

            healthController?.abort();
        };

    }, []);


    // ----------------------------------------
    // NEW: TRACK USER SCROLL POSITION
    // ----------------------------------------

    function handleScroll() {

        const container =
            scrollContainerRef.current;

        if (!container) {
            return;
        }

        const distanceFromBottom =
            container.scrollHeight -
            container.scrollTop -
            container.clientHeight;

        shouldAutoScrollRef.current =
            distanceFromBottom < 120;
    }


    // ----------------------------------------
    // RESET SCROLL ON CONVERSATION SWITCH
    // ----------------------------------------

    useEffect(() => {

        shouldAutoScrollRef.current = true;

    }, [activeConversationId]);


    // ----------------------------------------
    // AUTO-SCROLL DURING STREAMING
    // ----------------------------------------

    useEffect(() => {

        if (!shouldAutoScrollRef.current) {
            return;
        }

        messagesEndRef.current?.scrollIntoView({
            behavior: "instant",
            block: "end",
        });

    }, [
        messages.length,

        activeConversationId,

        activeStreamingMessage?.content,

        isLoading,
    ]);


    // ----------------------------------------
    // CANCEL REQUEST ON COMPONENT UNMOUNT
    // ----------------------------------------

    useEffect(() => {

        return () => {

            activeRequestRef.current
                ?.controller.abort();

            activeRequestRef.current = null;
        };

    }, []);


    // ----------------------------------------
    // NEW: SAVE FINAL OR PARTIAL RESPONSE
    // ----------------------------------------

    function finalizeRequest(
        request: ActiveRequest,

        status: MessageStatus,

        saveResponse = true
    ) {

        // Prevent old requests from modifying new chats
        if (
            activeRequestRef.current !== request
        ) {
            return;
        }


        activeRequestRef.current = null;


        // Save assistant response only once
        if (
            saveResponse &&
            request.assistantMessage.content.trim()
        ) {

            appendMessage(
                request.conversationId,
                {
                    ...request.assistantMessage,

                    status,
                }
            );
        }


        // Remove temporary streaming state
        setStreamingState(null);
    }


    // ----------------------------------------
    // NEW: STOP GENERATION
    // ----------------------------------------

    function handleStop(
        savePartial = true
    ) {

        const request =
            activeRequestRef.current;

        if (!request) {
            return;
        }


        // Cancel the browser streaming request
        request.controller.abort();


        // Preserve any text already generated
        finalizeRequest(
            request,

            "stopped",

            savePartial
        );
    }


    // ----------------------------------------
    // SEND MESSAGE WITH STREAMING
    // ----------------------------------------

    async function handleSendMessage(
        question: string
    ) {

        const trimmedQuestion =
            question.trim();


        if (
            !isHydrated ||
            !trimmedQuestion ||
            trimmedQuestion.length > 2000 ||
            activeRequestRef.current
        ) {
            return;
        }


        setError(null);

        shouldAutoScrollRef.current = true;


        // STEP 1:
        // Capture history before adding new question.
        // Exclude interrupted assistant responses
        // from the model's conversation context.

        const history: ChatHistoryMessage[] =
            messages
                .filter((message) =>

                    message.role === "user" ||

                    (
                        message.status !== "stopped" &&
                        message.status !== "error" &&
                        message.status !== "streaming"
                    )
                )
                .map((message) => ({
                    role: message.role,

                    content: message.content,
                }));


        // STEP 2:
        // Create user message.

        const userMessage: Message = {

            id: crypto.randomUUID(),

            role: "user",

            content: trimmedQuestion,

            createdAt: new Date().toISOString(),

            status: "completed",
        };


        // STEP 3:
        // Create or update conversation.

        let conversationId: string;


        if (activeConversationId) {

            conversationId =
                activeConversationId;

            appendMessage(
                conversationId,

                userMessage
            );

        } else {

            conversationId = createConversation(
                userMessage
            );
        }


        // STEP 4:
        // Create temporary assistant message.

        const assistantMessage: Message = {

            id: crypto.randomUUID(),

            role: "assistant",

            content: "",

            createdAt: new Date().toISOString(),

            status: "streaming",
        };


        const controller =
            new AbortController();


        const request: ActiveRequest = {

            conversationId,

            controller,

            assistantMessage,
        };


        activeRequestRef.current = request;


        setStreamingState({
            conversationId,

            message: {
                ...assistantMessage,
            },
        });


        try {

            // STEP 5:
            // Open streaming connection.

            const completeAnswer = await streamMessage(

                trimmedQuestion,

                history,

                {

                    onStart: () => {

                        if (
                            activeRequestRef.current !== request
                        ) {
                            return;
                        }

                        setIsOnline(true);
                    },


                    // Called whenever new text arrives
                    onChunk: (chunk) => {

                        if (
                            controller.signal.aborted ||

                            activeRequestRef.current !== request
                        ) {
                            return;
                        }


                        // Keep the complete response in a ref.
                        // This avoids stale React state when
                        // the visitor presses Stop.

                        request.assistantMessage.content +=
                            chunk;


                        // Update visible assistant response.
                        // Copy the object so React can detect
                        // the state change.

                        setStreamingState({

                            conversationId,

                            message: {
                                ...request.assistantMessage,
                            },
                        });
                    },
                },

                controller.signal
            );


            // STEP 6:
            // Ignore stale or cancelled responses.

            if (
                controller.signal.aborted ||

                activeRequestRef.current !== request
            ) {
                return;
            }


            // STEP 7:
            // Store complete generated answer.

            request.assistantMessage.content =
                completeAnswer;


            finalizeRequest(
                request,

                "completed"
            );


        } catch (err) {

            if (
                controller.signal.aborted ||

                activeRequestRef.current !== request
            ) {
                return;
            }


            setError(

                err instanceof Error

                    ? err.message

                    : "Something went wrong. Please try again."
            );


            // Preserve any partial response on failure
            finalizeRequest(
                request,

                "error"
            );
        }
    }


    // ----------------------------------------
    // START A NEW CONVERSATION
    // ----------------------------------------

    function handleNewChat() {

        // Save partial answer before switching
        handleStop(true);

        setError(null);

        startNewChat();

        if (window.innerWidth < 768) {

            setIsSidebarOpen(false);
        }
    }


    // ----------------------------------------
    // SWITCH CONVERSATIONS
    // ----------------------------------------

    function handleSelectConversation(
        conversationId: string
    ) {

        if (
            conversationId === activeConversationId
        ) {
            return;
        }


        // Stop current stream and save partial answer
        handleStop(true);

        setError(null);

        selectConversation(
            conversationId
        );
    }


    // ----------------------------------------
    // DELETE CONVERSATION
    // ----------------------------------------

    function handleDeleteConversation(
        conversationId: string
    ) {

        if (
            activeRequestRef.current
                ?.conversationId === conversationId
        ) {

            // Do not save a partial response
            // into a conversation being deleted.
            handleStop(false);
        }


        if (
            activeConversationId === conversationId
        ) {

            setError(null);
        }


        deleteConversation(
            conversationId
        );
    }


    // ----------------------------------------
    // CLEAR ALL HISTORY
    // ----------------------------------------

    function handleClearHistory() {

        handleStop(false);

        setError(null);

        clearHistory();
    }


    // ----------------------------------------
    // WAIT FOR LOCALSTORAGE HYDRATION
    // ----------------------------------------

    if (!isHydrated) {

        return (

            <div className="flex h-dvh items-center justify-center bg-[#171717] text-neutral-400">

                <div className="flex items-center gap-3">

                    <LoaderCircle
                        size={20}
                        className="animate-spin"
                    />

                    <span className="text-sm">
                        Loading Ask DK...
                    </span>

                </div>

            </div>
        );
    }


    // ----------------------------------------
    // MAIN UI
    // ----------------------------------------

    return (

        <div className="flex h-dvh overflow-hidden bg-[#171717] text-neutral-100">


            {/* Conversation sidebar */}
            <ChatSidebar

                isOpen={isSidebarOpen}

                onClose={() =>
                    setIsSidebarOpen(false)
                }

                onNewChat={handleNewChat}

                onSelectQuestion={handleSendMessage}

                conversations={conversations}

                activeConversationId={
                    activeConversationId
                }

                onSelectConversation={
                    handleSelectConversation
                }

                onRenameConversation={
                    renameConversation
                }

                onDeleteConversation={
                    handleDeleteConversation
                }

                onClearHistory={
                    handleClearHistory
                }

            />


            {/* Main conversation area */}
            <main className="flex min-w-0 flex-1 flex-col">


                {/* Existing header */}
                <ChatHeader

                    onToggleSidebar={() =>
                        setIsSidebarOpen(
                            (previous) => !previous
                        )
                    }

                    isSidebarOpen={isSidebarOpen}

                    isOnline={isOnline}

                />


                {/* LocalStorage error */}
                {storageError && (

                    <div
                        role="alert"
                        className="border-b border-amber-900/50 bg-amber-950/30 px-4 py-2 text-center text-xs text-amber-300"
                    >

                        {storageError}

                    </div>

                )}


                {/* Scrollable message container */}
                <div

                    ref={scrollContainerRef}

                    onScroll={handleScroll}

                    className="flex min-h-0 flex-1 flex-col overflow-y-auto"

                >


                    {/* Welcome screen */}
                    {messages.length === 0 &&
                        !activeStreamingMessage ? (

                        <div className="flex flex-1 items-center justify-center">

                            <WelcomeScreen
                                onSelectQuestion={
                                    handleSendMessage
                                }
                            />

                        </div>

                    ) : (

                        <div className="mx-auto w-full max-w-3xl space-y-8 px-4 py-8 sm:px-6">


                            {/* Saved conversation messages */}
                            {messages.map((message) => (

                                <ChatMessage

                                    key={message.id}

                                    message={message}

                                />

                            ))}


                            {/* Before first text chunk arrives */}
                            {isLoading &&
                                !activeStreamingMessage?.content && (

                                    <TypingIndicator />

                                )}


                            {/* NEW: Live streaming response */}
                            {activeStreamingMessage?.content && (

                                <ChatMessage

                                    key={activeStreamingMessage.id}

                                    message={
                                        activeStreamingMessage
                                    }

                                    isStreaming={true}

                                />

                            )}


                            {/* API error */}
                            {error && (

                                <div

                                    role="alert"

                                    className="flex items-start gap-3 rounded-xl border border-red-900/60 bg-red-950/30 p-4 text-sm text-red-300"

                                >

                                    <AlertCircle
                                        size={18}
                                        className="mt-0.5 shrink-0"
                                    />

                                    <p className="flex-1">
                                        {error}
                                    </p>

                                    <button

                                        type="button"

                                        onClick={() =>
                                            setError(null)
                                        }

                                        aria-label="Dismiss error"

                                        className="text-red-400 hover:text-red-200"

                                    >

                                        <X size={16} />

                                    </button>

                                </div>

                            )}


                            {/* Auto-scroll target */}
                            <div ref={messagesEndRef} />

                        </div>

                    )}

                </div>


                {/* Existing input component */}
                <ChatInput

                    key={
                        activeConversationId ??
                        "new-chat"
                    }

                    onSend={handleSendMessage}

                    onStop={() =>
                        handleStop(true)
                    }

                    isLoading={isLoading}

                />

            </main>

        </div>
    );
}
