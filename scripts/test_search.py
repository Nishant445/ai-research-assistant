from app.services.search_service import SearchService


def main():

    search_service = SearchService()

    query = "Applications of artificial intelligence in healthcare"

    print(f"Research query: {query}\n")

    sources = search_service.search(
        query=query,
        max_results=3,
    )

    print(f"Total sources collected: {len(sources)}\n")

    for index, source in enumerate(sources, start=1):

        print(f"Source {index}")
        print(f"Title: {source.title}")
        print(f"URL: {source.url}")
        print(f"Relevance score: {source.score}")
        print(f"Content preview: {source.content[:300]}")
        print("-" * 70)

    if not sources:
        raise RuntimeError("No valid research sources returned.")


if __name__ == "__main__":
    main()
