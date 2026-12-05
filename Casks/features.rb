cask "features" do
  version "0.1.0,2000"
  sha256 "7835f9c3d20b46a622df1aaae56a70ee58c72f73e2b4f5dd48553bd7980c9ca2"

  url "https://downloads.getfeatures.app/Features-#{version.csv.second}.zip"
  name "Features"
  desc "Run AI coding agents on features that span several repositories"
  homepage "https://getfeatures.app/"

  livecheck do
    url "https://downloads.getfeatures.app/appcast.xml"
    strategy :sparkle
  end

  auto_updates true
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "Features.app"

  # Application Support/Features also holds the Git worktrees of your features, which may have
  # uncommitted work, so zap leaves it for you to delete (see the caveats).
  zap trash: [
    "~/Library/Caches/app.getfeatures.Features",
    "~/Library/Caches/Features",
    "~/Library/HTTPStorages/app.getfeatures.Features",
    "~/Library/Preferences/app.getfeatures.Features.plist",
    "~/Library/Saved Application State/app.getfeatures.Features.savedState",
  ]

  caveats <<~EOS
    Features updates itself (Features > Check for Updates...).

    Your projects, conversations and the Git worktrees of your features stay in
    ~/Library/Application Support/Features, even after `brew uninstall --zap`.
    Commit or push anything you want to keep before deleting that folder.
  EOS
end
