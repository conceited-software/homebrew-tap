cask "features" do
  version "1.0,2501"
  sha256 "006de4556963c5e41f65a7aec7f72373d70bd3aad9ab54aba6b42290317ec806"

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
