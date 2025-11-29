from logger import logger

def query_chain(chain, query):
    try:
        logger.info(f"Processing query: {query}")
        result = chain({"query": query})
        response = {
            "response": result["result"],
            "sources": [doc.metadata.get("source", "") for doc in result.get("source_documents", [])]
        }

        logger.debug(f"Query result: {response}")
        return response
    except Exception as e:
        logger.error(f"Error processing query: {e}", exc_info=True)
        raise e

