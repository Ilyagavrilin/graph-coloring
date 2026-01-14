{
  description = "Chromatic number via Z3 (graph coloring)";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs = { self, nixpkgs }:
    let
      systems = [ "x86_64-linux" "aarch64-linux" "x86_64-darwin" "aarch64-darwin" ];
      forAllSystems = f: nixpkgs.lib.genAttrs systems (system: f system);
    in
    {
      devShells = forAllSystems (system:
        let
          pkgs = import nixpkgs { inherit system; };
          pyEnv = pkgs.python3.withPackages (ps: [ ps.z3-solver ps.pytest ]);
        in
        {
          default = pkgs.mkShell {
            packages = [ pyEnv ];
          };
        }
      );
    };
}
