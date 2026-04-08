import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
    }

    public isActive(link: string) {
        return location.pathname === link || (link !== '/admin' && location.pathname.startsWith(link));
    }

    public async logout() {
        let res = await this.service.modal.show({
            title: '로그아웃',
            message: '정말 로그아웃 하시겠습니까?',
            action: '로그아웃',
            cancel: '취소',
            status: 'warning',
            actionBtn: 'warning'
        });
        if (!res) return;
        location.href = '/access';
    }
}
