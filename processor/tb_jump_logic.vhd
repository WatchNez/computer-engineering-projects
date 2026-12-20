-- Standalone portfolio testbench, written with AI assistance.
-- The two result bits are JumpOut and JumpReg, in that order.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity tb_jump_logic is
end entity;

architecture test of tb_jump_logic is
    signal opcode, funct : std_logic_vector(5 downto 0);
    signal jump_out, jump_reg : std_logic;
begin
    dut : entity work.JumpLogic
        port map (Opcode => opcode, Funct => funct,
                  JumpOut => jump_out, JumpReg => jump_reg);

    process
        variable expected : std_logic_vector(1 downto 0);
        variable direct_count, indirect_count : natural := 0;
    begin
        -- Sweep all twelve input bits, including the unused low bits for j and jal.
        for combination in 0 to 4095 loop
            opcode <= std_logic_vector(to_unsigned(combination / 64, 6));
            funct  <= std_logic_vector(to_unsigned(combination mod 64, 6));
            wait for 1 ns;

            case combination is
                when 128 to 255 => expected := "10";  -- opcodes 2 and 3
                when 8          => expected := "11";  -- opcode 0, funct 8
                when others     => expected := "00";
            end case;
            assert (jump_out & jump_reg) = expected
                report "Mismatch at opcode " & integer'image(combination / 64)
                    & ", funct " & integer'image(combination mod 64)
                severity failure;

            if jump_reg = '1' then
                indirect_count := indirect_count + 1;
            elsif jump_out = '1' then
                direct_count := direct_count + 1;
            end if;
        end loop;
        report "PASS 4096 combinations, " & integer'image(direct_count)
            & " direct, " & integer'image(indirect_count) & " register";
        wait;
    end process;
end architecture;
