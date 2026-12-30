import AWMProtocol

def main : IO Unit :=
  IO.println (Lean.Json.mkObj [
    ("case", AWM.Loop.certificate), ("protocol", AWM.Protocol.certificate)]).compress
