


// import type {
//   ChatHistoryMessage,
//   ChatRequest,
//   ChatResponse,
//   HealthResponse,
// } from "@/types/chat";


// const API_URL = (
//   process.env.NEXT_PUBLIC_API_URL ||
//   "http://127.0.0.1:8000"
// ).replace(/\/+$/, "");


// // Keep these limits compatible with FastAPI
// const MAX_HISTORY_MESSAGES = 12;

// const MAX_MESSAGE_LENGTH = 4000;

// const MAX_HISTORY_CHARACTERS = 12000;


// // ------------------------------------------
// // Prepare history for the backend
// // ------------------------------------------

// function prepareApiHistory(
//   history: ChatHistoryMessage[]
// ): ChatHistoryMessage[] {

//   const prepared: ChatHistoryMessage[] = [];

//   let remainingCharacters =
//     MAX_HISTORY_CHARACTERS;

//   const recentMessages = history
//     .slice(-MAX_HISTORY_MESSAGES)
//     .reverse();

//   for (const message of recentMessages) {

//     if (remainingCharacters <= 0) {
//       break;
//     }

//     const content = message.content.trim();

//     if (!content) {
//       continue;
//     }

//     const limitedContent = content.slice(
//       0,
//       Math.min(
//         MAX_MESSAGE_LENGTH,
//         remainingCharacters
//       )
//     );

//     prepared.push({
//       role: message.role,
//       content: limitedContent,
//     });

//     remainingCharacters -= limitedContent.length;
//   }

//   return prepared.reverse();
// }


// // ------------------------------------------
// // Send question and conversation history
// // ------------------------------------------

// export async function sendMessage(
//   question: string,

//   history: ChatHistoryMessage[] = [],

//   signal?: AbortSignal

// ): Promise<ChatResponse> {

//   const requestBody: ChatRequest = {
//     question: question.trim(),

//     history: prepareApiHistory(history),
//   };

//   const response = await fetch(
//     `${API_URL}/api/chat`,
//     {
//       method: "POST",

//       headers: {
//         "Content-Type": "application/json",
//       },

//       body: JSON.stringify(requestBody),

//       signal,
//     }
//   );

//   if (!response.ok) {

//     const errorData = await response
//       .json()
//       .catch(() => null);

//     const errorMessage =
//       typeof errorData?.detail === "string"
//         ? errorData.detail
//         : "Unable to generate a response. Please try again.";

//     throw new Error(errorMessage);
//   }

//   const data = await response.json();

//   if (
//     typeof data.answer !== "string" ||
//     !data.answer.trim()
//   ) {
//     throw new Error(
//       "Invalid response received from the server."
//     );
//   }

//   return {
//     answer: data.answer,
//   };
// }


// // ------------------------------------------
// // Check backend availability
// // ------------------------------------------

// export async function checkHealth(
//   signal?: AbortSignal
// ): Promise<HealthResponse> {

//   const response = await fetch(
//     `${API_URL}/api/health`,
//     {
//       method: "GET",

//       cache: "no-store",

//       signal,
//     }
//   );

//   if (!response.ok) {
//     throw new Error(
//       "Backend is unavailable."
//     );
//   }

//   return response.json();
// }





import type {
  ChatHistoryMessage,
  ChatRequest,
  ChatResponse,
  HealthResponse,
  StreamEvent,
  StreamCallbacks,
} from "@/types/chat";


const API_URL = (
  process.env.NEXT_PUBLIC_API_URL ||
  "http://127.0.0.1:8000"
).replace(/\/+$/, "");


const MAX_HISTORY_MESSAGES = 12;

const MAX_MESSAGE_LENGTH = 4000;

const MAX_HISTORY_CHARACTERS = 12000;


// ------------------------------------------
// PREPARE CONVERSATION HISTORY
// ------------------------------------------

function prepareApiHistory(
  history: ChatHistoryMessage[]
): ChatHistoryMessage[] {

  const prepared: ChatHistoryMessage[] = [];

  let remainingCharacters =
    MAX_HISTORY_CHARACTERS;

  const recentMessages = history
    .slice(-MAX_HISTORY_MESSAGES)
    .reverse();

  for (const message of recentMessages) {

    if (remainingCharacters <= 0) {
      break;
    }

    const content = message.content.trim();

    if (!content) {
      continue;
    }

    const limitedContent = content.slice(
      0,
      Math.min(
        MAX_MESSAGE_LENGTH,
        remainingCharacters
      )
    );

    prepared.push({
      role: message.role,

      content: limitedContent,
    });

    remainingCharacters -= limitedContent.length;
  }

  return prepared.reverse();
}


// ------------------------------------------
// SHARED API ERROR HANDLING
// ------------------------------------------

async function getErrorMessage(
  response: Response
): Promise<string> {

  const errorData = await response
    .json()
    .catch(() => null);

  return typeof errorData?.detail === "string"
    ? errorData.detail
    : "Unable to generate a response. Please try again.";
}


// ------------------------------------------
// EXISTING: NORMAL CHAT REQUEST
// ------------------------------------------

export async function sendMessage(
  question: string,

  history: ChatHistoryMessage[] = [],

  signal?: AbortSignal

): Promise<ChatResponse> {

  const requestBody: ChatRequest = {
    question: question.trim(),

    history: prepareApiHistory(history),
  };

  const response = await fetch(
    `${API_URL}/api/chat`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify(requestBody),

      signal,
    }
  );

  if (!response.ok) {

    throw new Error(
      await getErrorMessage(response)
    );
  }

  const data = await response.json();

  if (
    typeof data.answer !== "string" ||
    !data.answer.trim()
  ) {

    throw new Error(
      "Invalid response received from the server."
    );
  }

  return {
    answer: data.answer,
  };
}


// ------------------------------------------
// NEW: PARSE SSE EVENT
// ------------------------------------------

function parseStreamEvent(
  rawEvent: string
): StreamEvent | null {

  const data = rawEvent
    .split(/\r?\n/)
    .filter((line) =>
      line.startsWith("data:")
    )
    .map((line) =>
      line.slice(5).replace(/^ /, "")
    )
    .join("\n");

  if (!data) {
    return null;
  }

  const event = JSON.parse(data);

  // Runtime validation of backend event data
  if (event?.type === "start") {
    return { type: "start" };
  }

  if (event?.type === "done") {
    return { type: "done" };
  }

  if (
    event?.type === "delta" &&
    typeof event.content === "string"
  ) {
    return {
      type: "delta",

      content: event.content,
    };
  }

  if (
    event?.type === "error" &&
    typeof event.message === "string"
  ) {
    return {
      type: "error",

      message: event.message,
    };
  }

  throw new Error(
    "Invalid streaming event received."
  );
}


// ------------------------------------------
// NEW: STREAMING CHAT REQUEST
// ------------------------------------------

export async function streamMessage(
  question: string,

  history: ChatHistoryMessage[],

  callbacks: StreamCallbacks,

  signal?: AbortSignal

): Promise<string> {

  const requestBody: ChatRequest = {
    question: question.trim(),

    history: prepareApiHistory(history),
  };


  // Step 1: Open streaming HTTP connection
  const response = await fetch(
    `${API_URL}/api/chat/stream`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",

        Accept: "text/event-stream",
      },

      body: JSON.stringify(requestBody),

      signal,

      cache: "no-store",
    }
  );


  // Step 2: Handle HTTP-level errors
  if (!response.ok) {

    throw new Error(
      await getErrorMessage(response)
    );
  }


  if (
    !response.headers
      .get("content-type")
      ?.includes("text/event-stream")
  ) {

    throw new Error(
      "The server did not return a streaming response."
    );
  }


  if (!response.body) {

    throw new Error(
      "Streaming is not supported by this response."
    );
  }


  // Step 3: Create a stream reader
  const reader = response.body.getReader();


  // Step 4: Decode incoming UTF-8 bytes
  const decoder = new TextDecoder("utf-8");


  // Incomplete SSE data is stored here
  let buffer = "";


  // Complete assistant answer
  let fullAnswer = "";


  // Track successful stream completion
  let receivedDoneEvent = false;


  // Process one complete SSE event
  function handleEvent(rawEvent: string) {

    const event = parseStreamEvent(
      rawEvent
    );

    if (!event) {
      return;
    }

    switch (event.type) {

      case "start":

        callbacks.onStart?.();

        break;


      case "delta":

        fullAnswer += event.content;

        // Immediately notify the UI
        callbacks.onChunk(
          event.content
        );

        break;


      case "done":

        receivedDoneEvent = true;

        callbacks.onDone?.();

        break;


      case "error":

        throw new Error(
          event.message
        );
    }
  }


  // Process all complete events currently in buffer
  function processBuffer() {

    while (!receivedDoneEvent) {

      const boundary = /\r?\n\r?\n/.exec(
        buffer
      );

      if (!boundary) {
        break;
      }

      const rawEvent = buffer.slice(
        0,
        boundary.index
      );

      buffer = buffer.slice(
        boundary.index +
        boundary[0].length
      );

      handleEvent(rawEvent);
    }
  }


  try {

    // Step 5: Continuously read incoming bytes
    while (!receivedDoneEvent) {

      const {
        value,
        done,
      } = await reader.read();


      if (done) {

        // Flush remaining decoder bytes
        buffer += decoder.decode();

        processBuffer();

        break;
      }


      // Preserve incomplete UTF-8 characters
      buffer += decoder.decode(
        value,
        {
          stream: true,
        }
      );


      // Protect against malformed oversized events
      if (buffer.length > 1000000) {

        throw new Error(
          "Streaming event exceeded the allowed size."
        );
      }


      // Step 6: Process complete SSE events
      processBuffer();
    }


    // A closed connection is not necessarily
    // a successfully completed generation.
    if (!receivedDoneEvent) {

      throw new Error(
        "The connection ended before the response completed."
      );
    }


    if (!fullAnswer.trim()) {

      throw new Error(
        "The assistant returned an empty response."
      );
    }


    // Step 7: Return complete generated answer
    return fullAnswer;


  } finally {

    // Release browser stream resources
    try {

      await reader.cancel();

    } catch {

      // Reader may already be closed or aborted.
    }

    reader.releaseLock();
  }
}


// ------------------------------------------
// HEALTH CHECK
// ------------------------------------------

export async function checkHealth(
  signal?: AbortSignal
): Promise<HealthResponse> {

  const response = await fetch(
    `${API_URL}/api/health`,
    {
      method: "GET",

      cache: "no-store",

      signal,
    }
  );

  if (!response.ok) {

    throw new Error(
      "Backend is unavailable."
    );
  }

  return response.json();
}
