
import type {
  ChatStorage,
  Conversation,
  Message,
} from "@/types/chat";


// LocalStorage configuration
export const STORAGE_KEY = "ask-dk-chat-history-v1";

export const STORAGE_VERSION = 1;

export const MAX_CONVERSATIONS = 50;

export const MAX_STORED_MESSAGES = 200;


// Default empty storage
export function createEmptyStorage(): ChatStorage {
  return {
    version: STORAGE_VERSION,
    conversations: [],
    activeConversationId: null,
  };
}


// Validate an individual message
function isValidMessage(value: unknown): value is Message {
  if (!value || typeof value !== "object") {
    return false;
  }

  const message = value as Partial<Message>;

  return (
    typeof message.id === "string" &&
    (message.role === "user" ||
      message.role === "assistant") &&
    typeof message.content === "string" &&
    typeof message.createdAt === "string"
  );
}


// Validate a saved conversation
function isValidConversation(
  value: unknown
): value is Conversation {
  if (!value || typeof value !== "object") {
    return false;
  }

  const conversation = value as Partial<Conversation>;

  return (
    typeof conversation.id === "string" &&
    typeof conversation.title === "string" &&
    typeof conversation.createdAt === "string" &&
    typeof conversation.updatedAt === "string" &&
    Array.isArray(conversation.messages) &&
    conversation.messages.every(isValidMessage)
  );
}


// Load saved conversations from the browser
export function loadChatStorage(): ChatStorage {

  // Prevent LocalStorage access during server rendering
  if (typeof window === "undefined") {
    return createEmptyStorage();
  }

  try {
    const storedData = localStorage.getItem(
      STORAGE_KEY
    );

    if (!storedData) {
      return createEmptyStorage();
    }

    const parsedData = JSON.parse(storedData);

    // Check storage format and version
    if (
      !parsedData ||
      parsedData.version !== STORAGE_VERSION ||
      !Array.isArray(parsedData.conversations)
    ) {
      return createEmptyStorage();
    }

    const conversations: Conversation[] =
      parsedData.conversations
        .filter(isValidConversation)
        .sort(
          (a: Conversation, b: Conversation) =>
            b.updatedAt.localeCompare(a.updatedAt)
        )
        .slice(0, MAX_CONVERSATIONS)
        .map((conversation: Conversation) => ({
          ...conversation,
          messages: conversation.messages.slice(
            -MAX_STORED_MESSAGES
          ),
        }));

    // Ensure the saved active conversation still exists
    const activeConversationId = conversations.some(
      (conversation) =>
        conversation.id === parsedData.activeConversationId
    )
      ? parsedData.activeConversationId
      : null;

    return {
      version: STORAGE_VERSION,
      conversations,
      activeConversationId,
    };

  } catch {
    // Invalid JSON or unavailable browser storage
    return createEmptyStorage();
  }
}


// Save conversation state to LocalStorage
export function saveChatStorage(
  storage: ChatStorage
): boolean {

  if (typeof window === "undefined") {
    return false;
  }

  try {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(storage)
    );

    return true;

  } catch {
    // Storage quota exceeded or storage unavailable
    return false;
  }
}


// Generate an initial title from the first question
export function generateChatTitle(
  question: string
): string {

  const cleanQuestion = question
    .trim()
    .replace(/\s+/g, " ");

  if (!cleanQuestion) {
    return "New chat";
  }

  const MAX_TITLE_LENGTH = 45;

  if (cleanQuestion.length <= MAX_TITLE_LENGTH) {
    return cleanQuestion;
  }

  return (
    cleanQuestion.slice(0, MAX_TITLE_LENGTH).trimEnd() +
    "..."
  );
}
