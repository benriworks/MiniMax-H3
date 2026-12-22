"""Build tiny random Wan-shaped repos on disk for a CPU smoke test (not real weights)."""
import sys, json, torch, sentencepiece as spm
from pathlib import Path
from diffusers import AutoencoderKLWan, WanTransformer3DModel, WanPipeline, UniPCMultistepScheduler
from transformers import UMT5Config, UMT5EncoderModel, T5TokenizerFast, T5Tokenizer
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
txt = out/"corpus.txt"; txt.write_text("\n".join(["a hooded woman runs across a rooftop at dusk",
  "soldiers open the door slowly", "the camera tracks her jump over the gap"]*50))
spm.SentencePieceTrainer.train(input=str(txt), model_prefix=str(out/"sp"), vocab_size=40, model_type="word", hard_vocab_limit=False)
tok = T5Tokenizer(vocab_file=str(out/"sp.model"), extra_ids=0)
torch.manual_seed(0)
te = UMT5EncoderModel(UMT5Config(vocab_size=tok.vocab_size+10, d_model=32, d_kv=8, d_ff=64, num_layers=1, num_heads=2))
def build(kind):
    if kind == "wan22":
        vae = AutoencoderKLWan(base_dim=12, decoder_base_dim=12, z_dim=48, dim_mult=[1,2,2,2], num_res_blocks=1,
              is_residual=True, in_channels=12, out_channels=12, patch_size=2, scale_factor_spatial=16,
              latents_mean=[0.0]*48, latents_std=[1.0]*48)
        tr = WanTransformer3DModel(patch_size=(1,2,2), num_attention_heads=2, attention_head_dim=8, in_channels=48,
              out_channels=48, text_dim=32, freq_dim=16, ffn_dim=32, num_layers=1, rope_max_seq_len=64)
        pipe = WanPipeline(tokenizer=tok, text_encoder=te, vae=vae, transformer=tr,
              scheduler=UniPCMultistepScheduler(flow_shift=5.0, prediction_type="flow_prediction", use_flow_sigmas=True), expand_timesteps=True)
    else:
        vae = AutoencoderKLWan(base_dim=12, z_dim=16, dim_mult=[1,2,2,2], num_res_blocks=1)
        tr = WanTransformer3DModel(patch_size=(1,2,2), num_attention_heads=2, attention_head_dim=8, in_channels=16,
              out_channels=16, text_dim=32, freq_dim=16, ffn_dim=32, num_layers=1, rope_max_seq_len=64)
        pipe = WanPipeline(tokenizer=tok, text_encoder=te, vae=vae, transformer=tr,
              scheduler=UniPCMultistepScheduler(flow_shift=3.0, prediction_type="flow_prediction", use_flow_sigmas=True))
    return pipe
build("wan22").save_pretrained(out/"wan22-ti2v-5b")
p = build("wan21"); p.save_pretrained(out/"wan21-t2v-1.3b")
import shutil; shutil.rmtree(out/"wan21-t2v-1.3b"/"text_encoder")
print(json.load(open(out/"wan22-ti2v-5b"/"model_index.json")))
