






// // Supported message roles
// export type MessageRole = "user" | "assistant";


// // Individual message displayed in the UI
// export interface Message {
//   id: string;
//   role: MessageRole;
//   content: string;
//   createdAt: string;
// }


// // NEW: Message format sent to the backend
// export interface ChatHistoryMessage {
//   role: MessageRole;
//   content: string;
// }


// // NEW: Represents an independent conversation
// export interface Conversation {
//   id: string;
//   title: string;
//   messages: Message[];
//   createdAt: string;
//   updatedAt: string;
// }


// // NEW: Persistent chat storage structure
// export interface ChatStorage {
//   version: number;
//   conversations: Conversation[];
//   activeConversationId: string | null;
// }


// // UPDATED: API request with conversation history
// export interface ChatRequest {
//   question: string;
//   history: ChatHistoryMessage[];
// }


// export interface ChatResponse {
//   answer: string;
// }


// export interface HealthResponse {
//   status: string;
//   message: string;
// }





export type MessageRole =
  | "user"
  | "assistant";


// NEW: Track completed and interrupted messages
export type MessageStatus =
  | "completed"
  | "streaming"
  | "stopped"
  | "error";


export interface Message {
  id: string;

  role: MessageRole;

  content: string;

  createdAt: string;

  // Optional for compatibility with old chat history
  status?: MessageStatus;
}


export interface ChatHistoryMessage {
  role: MessageRole;

  content: string;
}


export interface Conversation {
  id: string;

  title: string;

  messages: Message[];

  createdAt: string;

  updatedAt: string;
}


export interface ChatStorage {
  version: number;

  conversations: Conversation[];

  activeConversationId: string | null;
}


export interface ChatRequest {
  question: string;

  history: ChatHistoryMessage[];
}


export interface ChatResponse {
  answer: string;
}


export interface HealthResponse {
  status: string;

  message: string;
}


// ------------------------------------------
// NEW: STREAMING EVENT TYPES
// ------------------------------------------

export type StreamEvent =
  | {
      type: "start";
    }
  | {
      type: "delta";
      content: string;
    }
  | {
      type: "done";
    }
  | {
      type: "error";
      message: string;
    };


// NEW: Streaming callbacks
export interface StreamCallbacks {
  onStart?: () => void;

  onChunk: (content: string) => void;

  onDone?: () => void;
}
