import javax.crypto.Cipher;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.PBEKeySpec;
import javax.crypto.spec.SecretKeySpec;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;

/**
 * 抗量子攻击的对称加密：AES-256-GCM + PBKDF2-HMAC-SHA256 密钥派生。
 *
 * 为什么抗量子：
 *  - 量子计算对对称加密的主要威胁是 Grover 算法，只能把暴力破解复杂度开平方，
 *    AES-256 在量子攻击下仍有约 128 位安全强度，被 NIST 认为是抗量子的。
 *  - Shor 算法破解的是 RSA / ECC 等公钥算法，本方案不使用公钥算法。
 *
 * 密文格式（Base64）：salt(16) | iv(12) | ciphertext+tag
 */
public class QuantumSafeCrypto {

    private static final int SALT_LEN = 16;
    private static final int IV_LEN = 12;
    private static final int TAG_BITS = 128;
    private static final int KEY_BITS = 256;
    private static final int ITERATIONS = 210_000;
    private static final SecureRandom RANDOM = new SecureRandom();

    /** 加密：输入原文和密钥字符串，输出 Base64 密文字符串 */
    public static String encrypt(String plainText, String password) throws Exception {
        byte[] salt = new byte[SALT_LEN];
        byte[] iv = new byte[IV_LEN];
        RANDOM.nextBytes(salt);
        RANDOM.nextBytes(iv);

        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, deriveKey(password, salt), new GCMParameterSpec(TAG_BITS, iv));
        byte[] encrypted = cipher.doFinal(plainText.getBytes(StandardCharsets.UTF_8));

        byte[] out = ByteBuffer.allocate(SALT_LEN + IV_LEN + encrypted.length)
                .put(salt).put(iv).put(encrypted).array();
        return Base64.getEncoder().encodeToString(out);
    }

    /** 解密：输入 Base64 密文和密钥字符串，输出原文；密钥错误或密文被篡改会抛异常 */
    public static String decrypt(String cipherText, String password) throws Exception {
        ByteBuffer buf = ByteBuffer.wrap(Base64.getDecoder().decode(cipherText));
        byte[] salt = new byte[SALT_LEN];
        byte[] iv = new byte[IV_LEN];
        buf.get(salt).get(iv);
        byte[] encrypted = new byte[buf.remaining()];
        buf.get(encrypted);

        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.DECRYPT_MODE, deriveKey(password, salt), new GCMParameterSpec(TAG_BITS, iv));
        return new String(cipher.doFinal(encrypted), StandardCharsets.UTF_8);
    }

    private static SecretKeySpec deriveKey(String password, byte[] salt) throws Exception {
        PBEKeySpec spec = new PBEKeySpec(password.toCharArray(), salt, ITERATIONS, KEY_BITS);
        try {
            byte[] key = SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256").generateSecret(spec).getEncoded();
            return new SecretKeySpec(key, "AES");
        } finally {
            spec.clearPassword();
        }
    }

    public static void main(String[] args) throws Exception {
        String plain = "你好，量子世界！Hello Quantum.";
        String key = "my-secret-key";

        String cipher = encrypt(plain, key);
        System.out.println("原文: " + plain);
        System.out.println("密文: " + cipher);
        System.out.println("解密: " + decrypt(cipher, key));
    }
}
