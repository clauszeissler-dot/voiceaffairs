#!/bin/zsh
# Dependency-free XCTest runner. No app launch, package resolution or xcodebuild.
set -euo pipefail
project_root="$(cd "$(dirname "$0")/.." && pwd)"
output_dir="$(mktemp -d /tmp/voiceaffairs-dashboard.XXXXXX)"
developer_dir="$(xcode-select -p)"
frameworks="$developer_dir/Platforms/MacOSX.platform/Developer/Library/Frameworks"
libraries="$developer_dir/Platforms/MacOSX.platform/Developer/usr/lib"
mkdir -p "$output_dir/Logic.xctest/Contents/MacOS"
swiftc -emit-library -module-name DashboardPresentationTests \
    -module-cache-path "$output_dir/cache" -F "$frameworks" -I "$libraries" -L "$libraries" \
    -Xlinker -rpath -Xlinker "$frameworks" -Xlinker -rpath -Xlinker "$libraries" \
    "$project_root/Sources/FlowLokal/DashboardPresentation.swift" \
    "$project_root/Tests/ShoutTests/DashboardPresentationTests.swift" \
    -o "$output_dir/Logic.xctest/Contents/MacOS/Logic"
xcrun xctest "$output_dir/Logic.xctest" 2>&1 | tee "$output_dir/green.log"
print "Beleg: $output_dir/green.log"
