package com.example.ops.model;

import com.example.ops.common.ApiResponse;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.*;
import org.springframework.data.domain.*;
import org.springframework.http.*;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.nio.file.*;
import java.util.*;

@RestController @RequestMapping("/api/wallet")
class WalletController {
    private final OperationsService ops; private final WalletRepo wallets; private final WalletTxRepo walletTx;
    WalletController(OperationsService ops, WalletRepo wallets, WalletTxRepo walletTx) { this.ops = ops; this.wallets = wallets; this.walletTx = walletTx; }
    @GetMapping @PreAuthorize("hasAuthority('WALLET_USE')") ApiResponse<Wallet> wallet() { return ApiResponse.ok(wallets.findByUserId(Current.user().id).orElse(null)); }
    @GetMapping("/transactions") @PreAuthorize("hasAuthority('WALLET_USE')") ApiResponse<Page<WalletTransaction>> tx(Pageable pageable) { return ApiResponse.ok(walletTx.findByWalletUserId(Current.user().id, pageable)); }
    @PostMapping("/recharge") @PreAuthorize("hasAuthority('WALLET_USE')") ApiResponse<WalletTransaction> recharge(@RequestBody WalletMutationRequest req) { return ApiResponse.ok(ops.mutateWallet(Enums.WalletTxType.RECHARGE, req)); }
    @PostMapping("/debit") @PreAuthorize("hasAuthority('WALLET_USE')") ApiResponse<WalletTransaction> debit(@RequestBody WalletMutationRequest req) { return ApiResponse.ok(ops.mutateWallet(Enums.WalletTxType.DEBIT, req)); }
    @PostMapping("/refund") @PreAuthorize("hasAuthority('WALLET_USE')") ApiResponse<WalletTransaction> refund(@RequestBody WalletMutationRequest req) { return ApiResponse.ok(ops.mutateWallet(Enums.WalletTxType.REFUND, req)); }
}
