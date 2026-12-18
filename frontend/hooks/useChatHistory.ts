
"use client";

import {
  useCallback,
  useEffect,
  useState,
} from "react";

import type {
  ChatStorage,
  Conversation,
  Message,
} from "@/types/chat";

import {
  createEmptyStorage,
  generateChatTitle,
  loadChatStorage,
  saveChatStorage,
  MAX_CONVERSATIONS,
  MAX_STORED_MESSAGES,
} from "@/lib/storage";


export function useChatHistory() {

  const [storage, setStorage] =
    useState<ChatStorage>(createEmptyStorage);

  // Prevent saving empty state before loading
  // existing LocalStorage data.
  const [isHydrated, setIsHydrated] =
    useState(false);

  const [storageError, setStorageError] =
    useState<string | null>(null);


  // ----------------------------------------
  // Restore saved conversations
  // ----------------------------------------

  useEffect(() => {
    setStorage(loadChatStorage());

    setIsHydrated(true);
  }, []);


  // ----------------------------------------
  // Automatically persist state changes
  // ----------------------------------------

  useEffect(() => {

    if (!isHydrated) {
      return;
    }

    const saved = saveChatStorage(storage);

    setStorageError(
      saved
        ? null
        : "Chat history could not be saved in this browser."
    );

  }, [storage, isHydrated]);


  // ----------------------------------------
  // Find the currently active conversation
  // ----------------------------------------

  const activeConversation =
    storage.conversations.find(
      (conversation) =>
        conversation.id === storage.activeConversationId
    ) ?? null;


  // ----------------------------------------
  // Create a new conversation
  // ----------------------------------------

  const createConversation = useCallback(
    (firstMessage: Message): string => {

      const conversationId = crypto.randomUUID();

      const now = new Date().toISOString();

      const conversation: Conversation = {
        id: conversationId,

        title: generateChatTitle(
          firstMessage.content
        ),

        messages: [firstMessage],

        createdAt: now,

        updatedAt: now,
      };

      setStorage((previous) => ({
        ...previous,

        conversations: [
          conversation,
          ...previous.conversations,
        ].slice(0, MAX_CONVERSATIONS),

        activeConversationId: conversationId,
      }));

      return conversationId;

    },
    []
  );


  // ----------------------------------------
  // Append a message to a specific conversation
  // ----------------------------------------

  const appendMessage = useCallback(
    (
      conversationId: string,
      message: Message
    ) => {

      setStorage((previous) => {

        const conversations =
          previous.conversations.map(
            (conversation) => {

              if (
                conversation.id !== conversationId
              ) {
                return conversation;
              }

              return {
                ...conversation,

                messages: [
                  ...conversation.messages,
                  message,
                ].slice(-MAX_STORED_MESSAGES),

                updatedAt: new Date().toISOString(),
              };
            }
          );

        // Recently updated conversations appear first
        conversations.sort(
          (a, b) =>
            b.updatedAt.localeCompare(a.updatedAt)
        );

        return {
          ...previous,
          conversations,
        };
      });

    },
    []
  );


  // ----------------------------------------
  // Start a blank chat
  // ----------------------------------------

  const startNewChat = useCallback(() => {

    // A conversation is only saved after
    // the visitor sends the first message.

    setStorage((previous) => ({
      ...previous,
      activeConversationId: null,
    }));

  }, []);


  // ----------------------------------------
  // Switch to an existing conversation
  // ----------------------------------------

  const selectConversation = useCallback(
    (conversationId: string) => {

      setStorage((previous) => {

        const exists =
          previous.conversations.some(
            (conversation) =>
              conversation.id === conversationId
          );

        if (!exists) {
          return previous;
        }

        return {
          ...previous,
          activeConversationId: conversationId,
        };
      });

    },
    []
  );


  // ----------------------------------------
  // Rename a conversation
  // ----------------------------------------

  const renameConversation = useCallback(
    (
      conversationId: string,
      newTitle: string
    ) => {

      const title = newTitle.trim().slice(0, 100);

      if (!title) {
        return;
      }

      setStorage((previous) => ({
        ...previous,

        conversations:
          previous.conversations.map(
            (conversation) =>
              conversation.id === conversationId
                ? {
                    ...conversation,
                    title,
                  }
                : conversation
          ),
      }));

    },
    []
  );


  // ----------------------------------------
  // Delete a conversation
  // ----------------------------------------

  const deleteConversation = useCallback(
    (conversationId: string) => {

      setStorage((previous) => {

        const conversations =
          previous.conversations.filter(
            (conversation) =>
              conversation.id !== conversationId
          );

        const activeConversationId =
          previous.activeConversationId ===
          conversationId
            ? null
            : previous.activeConversationId;

        return {
          ...previous,
          conversations,
          activeConversationId,
        };
      });

    },
    []
  );


  // ----------------------------------------
  // Clear all conversations
  // ----------------------------------------

  const clearHistory = useCallback(() => {

    const emptyStorage = createEmptyStorage();

    setStorage(emptyStorage);

    // Save immediately as well as through the effect.
    saveChatStorage(emptyStorage);

  }, []);


  return {
    conversations: storage.conversations,

    activeConversation,

    activeConversationId:
      storage.activeConversationId,

    isHydrated,

    storageError,

    createConversation,

    appendMessage,

    startNewChat,

    selectConversation,

    renameConversation,

    deleteConversation,

    clearHistory,
  };
}
