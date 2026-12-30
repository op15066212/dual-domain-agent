import AWMLifecycle

open Lean
def main : List String → IO Unit
  | [] => IO.println (Json.mkObj [
      ("case", AWM.Loop.certificate), ("protocol", AWM.Protocol.certificate),
      ("lifecycle", AWM.Lifecycle.certificate)]).compress
  | ["handoff-save"] => IO.println AWM.Lifecycle.Demo.savedJson.compress
  | ["handoff-import", mode] => do
    if !["current", "withdrawn"].contains mode then
      throw (IO.userError "unknown handoff case")
    let raw ← (← IO.getStdin).getLine
    match Json.parse raw >>= fromJson? with
    | .ok request => IO.println (AWM.Lifecycle.Demo.importCheckpoint mode request).compress
    | .error _ => IO.println "{\"accepted\":false}"
  | _ => throw (IO.userError "unknown export command")
