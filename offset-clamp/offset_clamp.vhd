-- Add a signed calibration offset to a signed 8-bit sample.
-- The output stays at the closest endpoint if the sum is out of range.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity offset_clamp is
    port (
        sample_in : in  signed(7 downto 0);
        bias_in   : in  signed(7 downto 0);
        corrected : out signed(7 downto 0);
        clipped   : out std_logic
    );
end entity;

architecture rtl of offset_clamp is
begin
    process (sample_in, bias_in)
        variable total : signed(8 downto 0);
    begin
        -- Extend both operands before adding. The full sum fits in nine bits.
        total := resize(sample_in, 9) + resize(bias_in, 9);
        -- If the two high bits match, removing the extra sign bit is safe.
        case total(8 downto 7) is
            when "01" =>
                corrected <= to_signed(127, 8);
                clipped   <= '1';
            when "10" =>
                corrected <= to_signed(-128, 8);
                clipped   <= '1';
            when "00" | "11" =>
                corrected <= total(7 downto 0);
                clipped   <= '0';
            when others =>
                corrected <= (others => 'X');
                clipped   <= 'X';
        end case;
    end process;
end architecture;
