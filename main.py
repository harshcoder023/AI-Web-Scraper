import streamlit as st
from scrape import scrape_website

st.set_page_config(page_title="AI Web Scraper Final", layout="wide")
st.title("🌐 AI Web Scraper")

# Input URLs
urls_input = st.text_area("Enter website URLs (comma-separated):")
filter_option = st.selectbox("Select content type:", ["All", "Text", "Links", "Images"])
search_query = st.text_input("Search/filter within scraped results (optional):")

if st.button("Scrape Websites"):
    urls = [u.strip() for u in urls_input.split(",") if u.strip()]
    if not urls:
        st.error("Please enter at least one valid URL.")
    else:
        scraped_results = []

        for url in urls:
            with st.spinner(f"Scraping {url} ..."):
                try:
                    result = scrape_website(url)
                    scraped_results.append(result)
                except Exception as e:
                    st.error(f"Error scraping {url}: {e}")

        st.success("✅ Scraping completed!")

        # Display results
        for result in scraped_results:
            st.subheader(f"Website: {result['url']}")
            tabs = st.tabs(["Text", "Links", "Images", "Download CSV"])

            # Filter helper
            def filter_items(items):
                if search_query:
                    return [item for item in items if search_query.lower() in item.lower()]
                return items

            if filter_option in ["All", "Text"]:
                with tabs[0]:
                    filtered_texts = filter_items(result['texts'])
                    st.text_area("Text Content", "\n".join(filtered_texts), height=250)

            if filter_option in ["All", "Links"]:
                with tabs[1]:
                    filtered_links = filter_items(result['links'])
                    for link in filtered_links:
                        st.markdown(f"- [{link}]({link})")

            if filter_option in ["All", "Images"]:
                with tabs[2]:
                    filtered_images = filter_items(result['images'])
                    for img in filtered_images:
                        if isinstance(img, str) and img.startswith("http"):
                            st.image(img, width=200)

            # CSV download
            with tabs[3]:
                with open(result['csv_path'], "rb") as f:
                    st.download_button(
                        label="Download CSV",
                        data=f,
                        file_name=result['csv_path'].split("/")[-1],
                        mime="text/csv"
                    )
