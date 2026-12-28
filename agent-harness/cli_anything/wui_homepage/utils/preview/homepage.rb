# Render the original academic homepage in a local build without editing index.md.
Jekyll::Hooks.register :site, :post_read do |site|
  site.pages.each do |page|
    next unless page.path == "index.md" && page.data["layout"] == "redirect-home"

    page.data["layout"] = "homepage"
  end
end
