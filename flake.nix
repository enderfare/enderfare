{
  description = "Development environment for the GitHub profile README generator";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = nixpkgs.lib.genAttrs systems;
    in {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
        in {
          default = pkgs.mkShell {
            packages = with pkgs; [
              uv
              gnumake
              python3
            ];

            shellHook = ''
              # Keep uv's project environment inside the repository.
              export UV_PROJECT_ENVIRONMENT="$PWD/.venv"
              uv sync --quiet
              export VIRTUAL_ENV="$UV_PROJECT_ENVIRONMENT"
              export PATH="$VIRTUAL_ENV/bin:$PATH"
              unset PYTHONHOME
            '';
          };
        });
    };
}
